import re
import json
from typing import List, Dict, Any, Optional, Tuple
from .text_chunker import TextChunk
from .llm_client import LLMClient


class TextSummarizer:
    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        max_summary_length: int = 2000,
        use_llm_for_summary: bool = True
    ):
        self.llm_client = llm_client or LLMClient()
        self.max_summary_length = max_summary_length
        self.use_llm_for_summary = use_llm_for_summary
        self.key_clause_keywords = [
            '竞业限制', '竞业禁止', '薪酬', '工资', '劳动报酬', '工作时间',
            '休息休假', '社会保险', '社保', '劳动保护', '工作条件',
            '合同期限', '试用期', '工作内容', '工作地点', '岗位',
            '解除', '终止', '离职', '保密', '商业秘密', '违约', '违约金'
        ]

    def _extract_key_sentences(
        self,
        text: str,
        top_k: int = 10
    ) -> List[str]:
        sentences = re.split(r'[。！？\n]', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        scored_sentences = []
        for i, sent in enumerate(sentences):
            score = 0
            for keyword in self.key_clause_keywords:
                if keyword in sent:
                    score += 2

            if i < 5:
                score += 1

            if len(sent) > 20 and len(sent) < 200:
                score += 1

            if score > 0:
                scored_sentences.append((score, i, sent))

        scored_sentences.sort(key=lambda x: (-x[0], x[1]))
        return [s[2] for s in scored_sentences[:top_k]]

    def _keyword_based_summary(
        self,
        chunk: TextChunk,
        clause_keywords: Dict[str, List[str]]
    ) -> Dict[str, Any]:
        found_clauses = {}

        for clause_name, keywords in clause_keywords.items():
            matched_keywords = []
            for kw in keywords:
                if re.search(re.escape(kw), chunk.content, re.IGNORECASE):
                    matched_keywords.append(kw)

            if matched_keywords:
                sentences = self._extract_key_sentences(chunk.content)
                found_clauses[clause_name] = {
                    'matched_keywords': matched_keywords,
                    'relevant_sentences': sentences[:5],
                    'section_title': chunk.section_title
                }

        return {
            'chunk_index': chunk.chunk_index,
            'section_title': chunk.section_title,
            'found_clauses': found_clauses,
            'has_relevant_content': len(found_clauses) > 0,
            'summary_length': len(chunk.content)
        }

    def _llm_based_summary(
        self,
        chunk: TextChunk,
        clause_names: List[str]
    ) -> Optional[Dict[str, Any]]:
        system_prompt = f"""你是一名专业的合同分析助手。请分析以下合同片段，提取与以下关键条款相关的内容：

关键条款列表：{', '.join(clause_names)}

请严格按照以下JSON格式输出：
{{
  "chunk_index": {chunk.chunk_index},
  "section_title": "{chunk.section_title or ''}",
  "found_clauses": {{
    "条款名称": {{
      "relevant_content": "提取的相关内容摘要",
      "content_complete": true/false,
      "needs_review": true/false
    }}
  }},
  "summary": "该片段的简要概述，不超过200字",
  "has_missing_clues": true/false
}}

如果没有找到任何相关内容，found_clauses返回空对象。"""

        try:
            prompt = f"请分析以下合同片段（第{chunk.chunk_index + 1}块）：\n\n{chunk.content[:3500]}"
            response = self.llm_client.generate_with_format(prompt, system_prompt)

            if not response:
                return None

            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
                result['chunk_index'] = chunk.chunk_index
                result['section_title'] = chunk.section_title
                return result
            return None
        except Exception as e:
            print(f"LLM 摘要失败 (chunk {chunk.chunk_index}): {str(e)}")
            return None

    def summarize_chunks(
        self,
        chunks: List[TextChunk],
        clause_definitions: List[Dict[str, Any]]
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        clause_keywords = {c['name']: c['keywords'] for c in clause_definitions}
        clause_names = [c['name'] for c in clause_definitions]

        summaries = []
        clause_presence = {name: False for name in clause_names}

        for chunk in chunks:
            if self.use_llm_for_summary and self.llm_client:
                summary = self._llm_based_summary(chunk, clause_names)
                if summary:
                    summaries.append(summary)
                    for clause_name in summary.get('found_clauses', {}).keys():
                        clause_presence[clause_name] = True
                else:
                    kw_summary = self._keyword_based_summary(chunk, clause_keywords)
                    summaries.append(kw_summary)
                    for clause_name in kw_summary.get('found_clauses', {}).keys():
                        clause_presence[clause_name] = True
            else:
                kw_summary = self._keyword_based_summary(chunk, clause_keywords)
                summaries.append(kw_summary)
                for clause_name in kw_summary.get('found_clauses', {}).keys():
                    clause_presence[clause_name] = True

        processing_stats = {
            'total_chunks': len(chunks),
            'summarized_chunks': len(summaries),
            'clause_presence': clause_presence,
            'found_clause_count': sum(1 for v in clause_presence.values() if v)
        }

        return summaries, processing_stats

    def generate_global_summary(
        self,
        chunk_summaries: List[Dict[str, Any]],
        clause_definitions: List[Dict[str, Any]]
    ) -> str:
        clause_names = [c['name'] for c in clause_definitions]
        found_clauses = []
        missing_clauses = []

        for summary in chunk_summaries:
            for clause in summary.get('found_clauses', {}).keys():
                if clause not in found_clauses:
                    found_clauses.append(clause)

        for name in clause_names:
            if name not in found_clauses:
                missing_clauses.append(name)

        sections = set()
        for summary in chunk_summaries:
            if summary.get('section_title'):
                sections.add(summary['section_title'])

        global_summary = f"合同摘要：\n"
        global_summary += f"• 共分析 {len(chunk_summaries)} 个文本块\n"
        global_summary += f"• 识别到 {len(sections)} 个主要章节\n"
        global_summary += f"• 已找到条款 ({len(found_clauses)}/{len(clause_names)})：{', '.join(found_clauses)}\n"
        if missing_clauses:
            global_summary += f"• 疑似缺失条款 ({len(missing_clauses)})：{', '.join(missing_clauses)}\n"

        return global_summary

    def build_review_context(
        self,
        chunk_summaries: List[Dict[str, Any]],
        max_length: int = 6000
    ) -> str:
        context_parts = []
        current_length = 0

        context_parts.append("=== 合同分块摘要 ===\n")

        for summary in chunk_summaries:
            chunk_index = summary.get('chunk_index', 0)
            section_title = summary.get('section_title', '未知章节')

            part = f"\n--- 第 {chunk_index + 1} 块: {section_title} ---\n"

            found = summary.get('found_clauses', {})
            if found:
                part += "找到相关条款：\n"
                for clause_name, details in found.items():
                    part += f"  - {clause_name}: "
                    if isinstance(details, dict):
                        if 'relevant_content' in details:
                            part += details['relevant_content'][:200]
                        elif 'relevant_sentences' in details:
                            part += '; '.join(details['relevant_sentences'][:2])
                    part += "\n"
            else:
                part += "未找到关键条款相关内容\n"

            if 'summary' in summary:
                part += f"摘要: {summary['summary']}\n"

            part_length = len(part)
            if current_length + part_length > max_length:
                remaining = max_length - current_length
                if remaining > 100:
                    context_parts.append(part[:remaining] + "\n...[内容过长已截断]")
                break

            context_parts.append(part)
            current_length += part_length

        return ''.join(context_parts)
