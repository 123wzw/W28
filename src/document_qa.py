import json
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from .llm_client import LLMClient


@dataclass
class TextMatch:
    start_pos: int
    end_pos: int
    matched_text: str
    similarity: float


@dataclass
class ContextWindow:
    text: str
    start_pos: int
    end_pos: int
    highlight_start: int
    highlight_end: int


class DocumentQA:
    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        context_chars_before: int = 1000,
        context_chars_after: int = 1000,
        max_context_length: int = 4000
    ):
        self.llm_client = llm_client or LLMClient()
        self.context_chars_before = context_chars_before
        self.context_chars_after = context_chars_after
        self.max_context_length = max_context_length

    def _normalize_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        return text

    def _find_exact_match(
        self,
        full_text: str,
        highlight_text: str
    ) -> Optional[TextMatch]:
        normalized_full = self._normalize_text(full_text)
        normalized_highlight = self._normalize_text(highlight_text)

        if len(normalized_highlight) < 5:
            return None

        start_idx = normalized_full.find(normalized_highlight)
        if start_idx != -1:
            end_idx = start_idx + len(normalized_highlight)
            return TextMatch(
                start_pos=start_idx,
                end_pos=end_idx,
                matched_text=normalized_highlight,
                similarity=1.0
            )

        return None

    def _find_fuzzy_match(
        self,
        full_text: str,
        highlight_text: str,
        min_match_length: int = 10
    ) -> Optional[TextMatch]:
        normalized_full = self._normalize_text(full_text)
        normalized_highlight = self._normalize_text(highlight_text)

        highlight_words = normalized_highlight.split()
        if len(highlight_words) < 3:
            return None

        best_match = None
        best_score = 0.0

        search_window = min(len(normalized_highlight) * 3, len(normalized_full))

        for i in range(0, len(normalized_full) - min_match_length, min_match_length // 2):
            window_end = min(i + search_window, len(normalized_full))
            window_text = normalized_full[i:window_end]

            match_count = 0
            for word in highlight_words:
                if word in window_text:
                    match_count += 1

            if match_count > 0:
                score = match_count / len(highlight_words)

                exact_pos = window_text.find(highlight_words[0])
                if exact_pos != -1:
                    actual_start = i + exact_pos
                    actual_end = actual_start + len(normalized_highlight)
                    actual_end = min(actual_end, len(normalized_full))

                    if score > best_score and score >= 0.6:
                        best_score = score
                        best_match = TextMatch(
                            start_pos=actual_start,
                            end_pos=actual_end,
                            matched_text=normalized_full[actual_start:actual_end],
                            similarity=score
                        )

                if best_score >= 0.9:
                    break

        return best_match

    def locate_highlight(
        self,
        full_text: str,
        highlight_text: str
    ) -> Optional[TextMatch]:
        if not full_text or not highlight_text:
            return None

        exact_match = self._find_exact_match(full_text, highlight_text)
        if exact_match:
            return exact_match

        fuzzy_match = self._find_fuzzy_match(full_text, highlight_text)
        if fuzzy_match:
            return fuzzy_match

        lines = full_text.split('\n')
        highlight_lines = highlight_text.split('\n')

        for i, line in enumerate(lines):
            if any(hl.strip() and hl.strip() in line for hl in highlight_lines if hl.strip()):
                start_pos = full_text.find(line)
                if start_pos != -1:
                    return TextMatch(
                        start_pos=start_pos,
                        end_pos=start_pos + len(line),
                        matched_text=line,
                        similarity=0.5
                    )

        return None

    def extract_context(
        self,
        full_text: str,
        match: TextMatch
    ) -> ContextWindow:
        context_start = max(0, match.start_pos - self.context_chars_before)
        context_end = min(len(full_text), match.end_pos + self.context_chars_after)

        if context_end - context_start > self.max_context_length:
            available_space = self.max_context_length - (match.end_pos - match.start_pos)
            if available_space > 0:
                before = min(self.context_chars_before, available_space // 2)
                after = available_space - before
                context_start = max(0, match.start_pos - before)
                context_end = min(len(full_text), match.end_pos + after)

        context_text = full_text[context_start:context_end]

        highlight_in_context_start = match.start_pos - context_start
        highlight_in_context_end = match.end_pos - context_start

        return ContextWindow(
            text=context_text,
            start_pos=context_start,
            end_pos=context_end,
            highlight_start=highlight_in_context_start,
            highlight_end=highlight_in_context_end
        )

    def _build_qa_prompt(
        self,
        context: ContextWindow,
        question: str,
        highlighted_text: str
    ) -> Tuple[str, str]:
        system_prompt = """你是一名专业的法律顾问，擅长分析合同条款和解答法律问题。
请基于提供的合同上下文，准确、专业地回答用户的问题。

回答要求：
1. 只能基于提供的上下文内容回答，不要编造信息
2. 如果上下文信息不足以回答问题，请明确说明
3. 引用相关原文来支持你的回答
4. 回答要专业、准确、有条理
5. 如果涉及法律风险，请明确指出风险点和建议"""

        display_context = context.text[:context.highlight_start]
        display_context += "「" + context.text[context.highlight_start:context.highlight_end] + "」"
        display_context += context.text[context.highlight_end:]

        prompt = f"""
用户高亮的合同内容：
{highlighted_text}

完整上下文（「」中为用户高亮的内容）：
{display_context}

用户的问题：
{question}

请基于以上信息回答用户的问题。"""

        return system_prompt, prompt

    def answer_question(
        self,
        full_text: str,
        highlight_text: str,
        question: str
    ) -> Dict[str, Any]:
        match = self.locate_highlight(full_text, highlight_text)

        if not match:
            return {
                "success": False,
                "error": "无法在文档中定位到高亮的文本",
                "error_code": "HIGHLIGHT_NOT_FOUND"
            }

        context = self.extract_context(full_text, match)

        system_prompt, prompt = self._build_qa_prompt(
            context,
            question,
            highlight_text
        )

        try:
            answer = self.llm_client.generate_with_format(prompt, system_prompt)

            if not answer:
                return {
                    "success": False,
                    "error": "模型未能生成回答",
                    "error_code": "NO_ANSWER"
                }

            return {
                "success": True,
                "answer": answer,
                "highlight_info": {
                    "original_text": highlight_text,
                    "matched_text": match.matched_text,
                    "start_position": match.start_pos,
                    "end_position": match.end_pos,
                    "similarity": match.similarity
                },
                "context_info": {
                    "context_start": context.start_pos,
                    "context_end": context.end_pos,
                    "context_length": len(context.text),
                    "highlight_in_context_start": context.highlight_start,
                    "highlight_in_context_end": context.highlight_end
                },
                "sources": [
                    {
                        "text": match.matched_text,
                        "start": match.start_pos,
                        "end": match.end_pos
                    }
                ]
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"生成回答时出错: {str(e)}",
                "error_code": "GENERATION_ERROR"
            }

    def answer_question_without_llm(
        self,
        full_text: str,
        highlight_text: str,
        question: str
    ) -> Dict[str, Any]:
        match = self.locate_highlight(full_text, highlight_text)

        if not match:
            return {
                "success": False,
                "error": "无法在文档中定位到高亮的文本",
                "error_code": "HIGHLIGHT_NOT_FOUND"
            }

        context = self.extract_context(full_text, match)

        keywords = {
            '风险': '可能存在的法律风险包括：',
            '解释': '该条款的含义是：',
            '含义': '该条款的含义是：',
            '效力': '该条款的法律效力：',
            '影响': '该条款可能产生的影响：',
            '注意': '需要注意的事项：',
        }

        hint = "基于高亮内容的上下文分析：\n\n"
        hint += f"高亮文本位于文档第 {match.start_pos}-{match.end_pos} 字符位置\n"
        hint += f"上下文长度: {len(context.text)} 字符\n\n"

        for kw, explanation in keywords.items():
            if kw in question:
                hint += f"{explanation}\n"
                hint += "（请启用 LLM 以获得更准确的法律分析）\n"
                break

        return {
            "success": True,
            "answer": hint,
            "highlight_info": {
                "original_text": highlight_text,
                "matched_text": match.matched_text,
                "start_position": match.start_pos,
                "end_position": match.end_pos,
                "similarity": match.similarity
            },
            "context_info": {
                "context_start": context.start_pos,
                "context_end": context.end_pos,
                "context_length": len(context.text)
            },
            "note": "这是关键词模式的基础分析，启用 LLM 可获得专业法律解答"
        }
