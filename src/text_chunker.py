import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class TextChunk:
    content: str
    chunk_index: int
    start_pos: int
    end_pos: int
    word_count: int
    section_title: Optional[str] = None


class TextChunker:
    def __init__(
        self,
        max_chunk_size: int = 4000,
        chunk_overlap: int = 200,
        preserve_sections: bool = True
    ):
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap
        self.preserve_sections = preserve_sections
        self.section_patterns = [
            r'第[一二三四五六七八九十百千\d]+[章节条]',
            r'^[一二三四五六七八九十]、',
            r'^\d+\.\s+',
            r'^\d+\.\d+\s+',
            r'^[A-Z][A-Z\s]+$',
            r'^##+\s+',
        ]

    def _detect_sections(self, text: str) -> List[Dict[str, Any]]:
        sections = []
        lines = text.split('\n')
        current_section = None
        current_content = []
        current_start = 0

        for i, line in enumerate(lines):
            is_section_title = False
            matched_pattern = None

            for pattern in self.section_patterns:
                if re.match(pattern, line.strip()) and len(line.strip()) < 100:
                    is_section_title = True
                    matched_pattern = line.strip()
                    break

            if is_section_title:
                if current_section is not None and current_content:
                    sections.append({
                        'title': current_section,
                        'content': '\n'.join(current_content),
                        'start_pos': current_start,
                        'end_pos': current_start + len('\n'.join(current_content))
                    })

                current_section = matched_pattern
                current_content = []
                current_start = text.find(line)
            elif current_section is not None:
                current_content.append(line)

        if current_section is not None and current_content:
            sections.append({
                'title': current_section,
                'content': '\n'.join(current_content),
                'start_pos': current_start,
                'end_pos': current_start + len('\n'.join(current_content))
            })

        if not sections:
            sections.append({
                'title': '全文',
                'content': text,
                'start_pos': 0,
                'end_pos': len(text)
            })

        return sections

    def _split_by_size(
        self,
        text: str,
        section_title: Optional[str] = None
    ) -> List[TextChunk]:
        chunks = []
        text_length = len(text)

        if text_length <= self.max_chunk_size:
            return [TextChunk(
                content=text,
                chunk_index=0,
                start_pos=0,
                end_pos=text_length,
                word_count=len(text.split()),
                section_title=section_title
            )]

        start = 0
        chunk_index = 0

        while start < text_length:
            end = min(start + self.max_chunk_size, text_length)

            if end < text_length:
                last_period = text.rfind('。', start, end)
                last_newline = text.rfind('\n', start, end)
                last_space = text.rfind(' ', start, end)

                split_point = max(last_period, last_newline, last_space)
                if split_point > start + self.max_chunk_size // 2:
                    end = split_point + 1

            chunk_content = text[start:end].strip()
            if chunk_content:
                chunks.append(TextChunk(
                    content=chunk_content,
                    chunk_index=chunk_index,
                    start_pos=start,
                    end_pos=end,
                    word_count=len(chunk_content.split()),
                    section_title=section_title
                ))
                chunk_index += 1

            start = end - self.chunk_overlap
            if start >= text_length:
                break

        return chunks

    def chunk_text(self, text: str) -> List[TextChunk]:
        if not text or not text.strip():
            return []

        if self.preserve_sections:
            sections = self._detect_sections(text)
            all_chunks = []
            global_chunk_index = 0

            for section in sections:
                section_chunks = self._split_by_size(
                    section['content'],
                    section_title=section['title']
                )
                for chunk in section_chunks:
                    chunk.chunk_index = global_chunk_index
                    chunk.start_pos += section['start_pos']
                    chunk.end_pos += section['start_pos']
                    all_chunks.append(chunk)
                    global_chunk_index += 1

            return all_chunks
        else:
            return self._split_by_size(text)

    def chunk_text_by_paragraph(self, text: str) -> List[TextChunk]:
        paragraphs = re.split(r'\n\s*\n', text)
        chunks = []
        current_chunk = []
        current_length = 0
        chunk_index = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            para_length = len(para)

            if current_length + para_length <= self.max_chunk_size:
                current_chunk.append(para)
                current_length += para_length + 2
            else:
                if current_chunk:
                    chunk_content = '\n\n'.join(current_chunk)
                    chunks.append(TextChunk(
                        content=chunk_content,
                        chunk_index=chunk_index,
                        start_pos=text.find(chunk_content),
                        end_pos=text.find(chunk_content) + len(chunk_content),
                        word_count=len(chunk_content.split())
                    ))
                    chunk_index += 1

                if para_length > self.max_chunk_size:
                    sub_chunks = self._split_by_size(para)
                    for sc in sub_chunks:
                        sc.chunk_index = chunk_index
                        chunks.append(sc)
                        chunk_index += 1
                    current_chunk = []
                    current_length = 0
                else:
                    current_chunk = [para]
                    current_length = para_length + 2

        if current_chunk:
            chunk_content = '\n\n'.join(current_chunk)
            chunks.append(TextChunk(
                content=chunk_content,
                chunk_index=chunk_index,
                start_pos=text.find(chunk_content),
                end_pos=text.find(chunk_content) + len(chunk_content),
                word_count=len(chunk_content.split())
            ))

        return chunks

    def get_chunk_stats(self, chunks: List[TextChunk]) -> Dict[str, Any]:
        if not chunks:
            return {'total_chunks': 0, 'avg_word_count': 0, 'max_word_count': 0}

        word_counts = [c.word_count for c in chunks]
        return {
            'total_chunks': len(chunks),
            'avg_word_count': sum(word_counts) // len(word_counts),
            'max_word_count': max(word_counts),
            'min_word_count': min(word_counts),
            'sections': list(set(c.section_title for c in chunks if c.section_title))
        }
