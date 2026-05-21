import json
import re
from typing import Dict, List, Any, Optional
from .llm_client import LLMClient
from .text_chunker import TextChunker, TextChunk
from .text_summarizer import TextSummarizer


class ContractReviewer:
    KEY_CLAUSES = [
        {
            "name": "竞业限制",
            "keywords": ["竞业限制", "竞业禁止", "不竞争", "non-compete", "non compete"],
            "description": "限制员工在离职后一定期限内不得从事与原单位竞争的业务"
        },
        {
            "name": "薪酬结构",
            "keywords": ["薪酬结构", "工资构成", "薪资结构", "劳动报酬", "基本工资", "绩效工资", "津贴", "补贴"],
            "description": "明确员工的工资构成、发放标准和发放时间"
        },
        {
            "name": "工作时间与休息休假",
            "keywords": ["工作时间", "休息休假", "工时制度", "带薪年休假", "法定节假日", "加班"],
            "description": "明确工作时间、休息休假制度和加班待遇"
        },
        {
            "name": "社会保险",
            "keywords": ["社会保险", "社保", "五险一金", "养老保险", "医疗保险", "失业保险", "工伤保险", "生育保险"],
            "description": "明确用人单位应当为劳动者缴纳的社会保险"
        },
        {
            "name": "劳动保护与工作条件",
            "keywords": ["劳动保护", "工作条件", "职业危害", "安全生产"],
            "description": "明确劳动保护、工作条件和职业危害防护"
        },
        {
            "name": "合同期限",
            "keywords": ["合同期限", "劳动合同期限", "固定期限", "无固定期限", "试用期"],
            "description": "明确劳动合同的期限和试用期约定"
        },
        {
            "name": "工作内容与工作地点",
            "keywords": ["工作内容", "工作地点", "岗位", "职位", "职责"],
            "description": "明确员工的工作内容和工作地点"
        },
        {
            "name": "劳动合同解除与终止",
            "keywords": ["解除", "终止", "辞退", "辞职", "离职"],
            "description": "明确劳动合同解除和终止的条件和程序"
        },
        {
            "name": "保密条款",
            "keywords": ["保密", "商业秘密", "保密义务", "confidential"],
            "description": "明确员工对用人单位商业秘密的保密义务"
        },
        {
            "name": "违约责任",
            "keywords": ["违约责任", "违约金", "赔偿责任", "损失赔偿"],
            "description": "明确双方违约时应当承担的责任"
        }
    ]

    def __init__(
        self,
        max_chunk_size: int = 4000,
        chunk_overlap: int = 200,
        use_llm_for_summary: bool = False,
        long_text_threshold: int = 8000
    ):
        self.llm_client = LLMClient()
        self.text_chunker = TextChunker(
            max_chunk_size=max_chunk_size,
            chunk_overlap=chunk_overlap,
            preserve_sections=True
        )
        self.text_summarizer = TextSummarizer(
            llm_client=self.llm_client,
            use_llm_for_summary=use_llm_for_summary
        )
        self.long_text_threshold = long_text_threshold

    def _keyword_check(self, text: str) -> List[Dict[str, Any]]:
        missing_clauses = []

        for clause in self.KEY_CLAUSES:
            found = False
            for keyword in clause["keywords"]:
                if re.search(re.escape(keyword), text, re.IGNORECASE):
                    found = True
                    break

            if not found:
                missing_clauses.append({
                    "clause_name": clause["name"],
                    "description": clause["description"],
                    "detection_method": "keyword"
                })

        return missing_clauses

    def _llm_review(self, text: str) -> List[Dict[str, Any]]:
        system_prompt = """你是一名专业的劳动合同审查律师。请仔细审查以下劳动合同文本，识别其中缺失的关键条款。

关键条款包括：
1. 竞业限制 - 限制员工在离职后一定期限内不得从事与原单位竞争的业务
2. 薪酬结构 - 明确员工的工资构成、发放标准和发放时间
3. 工作时间与休息休假 - 明确工作时间、休息休假制度和加班待遇
4. 社会保险 - 明确用人单位应当为劳动者缴纳的社会保险
5. 劳动保护与工作条件 - 明确劳动保护、工作条件和职业危害防护
6. 合同期限 - 明确劳动合同的期限和试用期约定
7. 工作内容与工作地点 - 明确员工的工作内容和工作地点
8. 劳动合同解除与终止 - 明确劳动合同解除和终止的条件和程序
9. 保密条款 - 明确员工对用人单位商业秘密的保密义务
10. 违约责任 - 明确双方违约时应当承担的责任

请严格按照以下JSON格式输出结果，不要包含任何其他文字：
{
  "missing_clauses": [
    {
      "clause_name": "条款名称",
      "description": "条款说明",
      "suggestion": "具体的修改建议，建议包含完整的条款内容示例",
      "importance": "high/medium/low"
    }
  ]
}

如果没有缺失条款，返回：
{
  "missing_clauses": []
}
"""

        prompt = f"请审查以下劳动合同文本：\n\n{text}"

        try:
            response = self.llm_client.generate_with_format(prompt, system_prompt)
            if not response:
                return []

            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
                return result.get("missing_clauses", [])
            return []
        except Exception as e:
            print(f"LLM 审查出错: {str(e)}")
            return []

    def _llm_review_with_summary(
        self,
        chunk_summaries: List[Dict[str, Any]],
        global_summary: str
    ) -> List[Dict[str, Any]]:
        system_prompt = """你是一名专业的劳动合同审查律师。基于以下合同分块摘要，分析合同中缺失的关键条款。

关键条款包括：
1. 竞业限制 - 限制员工在离职后一定期限内不得从事与原单位竞争的业务
2. 薪酬结构 - 明确员工的工资构成、发放标准和发放时间
3. 工作时间与休息休假 - 明确工作时间、休息休假制度和加班待遇
4. 社会保险 - 明确用人单位应当为劳动者缴纳的社会保险
5. 劳动保护与工作条件 - 明确劳动保护、工作条件和职业危害防护
6. 合同期限 - 明确劳动合同的期限和试用期约定
7. 工作内容与工作地点 - 明确员工的工作内容和工作地点
8. 劳动合同解除与终止 - 明确劳动合同解除和终止的条件和程序
9. 保密条款 - 明确员工对用人单位商业秘密的保密义务
10. 违约责任 - 明确双方违约时应当承担的责任

请严格按照以下JSON格式输出结果，不要包含任何其他文字：
{
  "missing_clauses": [
    {
      "clause_name": "条款名称",
      "description": "条款说明",
      "suggestion": "具体的修改建议，建议包含完整的条款内容示例",
      "importance": "high/medium/low",
      "evidence": "从摘要中找到的支持该判断的依据"
    }
  ]
}

如果没有缺失条款，返回：
{
  "missing_clauses": []
}
"""

        review_context = self.text_summarizer.build_review_context(
            chunk_summaries,
            max_length=6000
        )

        prompt = f"以下是合同的全局摘要：\n{global_summary}\n\n以下是合同分块的详细摘要：\n{review_context}\n\n请基于以上信息审查合同缺失的关键条款。"

        try:
            response = self.llm_client.generate_with_format(prompt, system_prompt)
            if not response:
                return []

            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                result = json.loads(json_match.group())
                return result.get("missing_clauses", [])
            return []
        except Exception as e:
            print(f"LLM 摘要审查出错: {str(e)}")
            return []

    def _process_long_text(
        self,
        text: str,
        use_llm: bool = True
    ) -> Dict[str, Any]:
        chunks = self.text_chunker.chunk_text(text)
        chunk_stats = self.text_chunker.get_chunk_stats(chunks)

        chunk_summaries, processing_stats = self.text_summarizer.summarize_chunks(
            chunks,
            self.KEY_CLAUSES
        )

        global_summary = self.text_summarizer.generate_global_summary(
            chunk_summaries,
            self.KEY_CLAUSES
        )

        if use_llm:
            llm_missing = self._llm_review_with_summary(
                chunk_summaries,
                global_summary
            )
        else:
            llm_missing = []

        keyword_missing = self._keyword_check(text)

        summary_detected_missing = []
        clause_presence = processing_stats.get('clause_presence', {})
        for clause in self.KEY_CLAUSES:
            if not clause_presence.get(clause['name'], False):
                summary_detected_missing.append({
                    "clause_name": clause['name'],
                    "description": clause['description'],
                    "detection_method": "summary_analysis"
                })

        combined = []
        seen = set()

        for clause in llm_missing:
            if clause["clause_name"] not in seen:
                combined.append(clause)
                seen.add(clause["clause_name"])

        for clause in summary_detected_missing:
            if clause["clause_name"] not in seen:
                combined.append({
                    **clause,
                    "suggestion": f"建议添加{clause['clause_name']}条款，{clause['description']}",
                    "importance": "medium"
                })
                seen.add(clause["clause_name"])

        for clause in keyword_missing:
            if clause["clause_name"] not in seen:
                combined.append({
                    **clause,
                    "suggestion": f"建议添加{clause['clause_name']}条款，{clause['description']}",
                    "importance": "medium"
                })
                seen.add(clause["clause_name"])

        return {
            "total_clauses_checked": len(self.KEY_CLAUSES),
            "missing_clauses_count": len(combined),
            "missing_clauses": combined,
            "review_method": "chunked_summarization_llm" if use_llm else "chunked_summarization_keyword",
            "processing_info": {
                "is_long_text": True,
                "text_length": len(text),
                **chunk_stats,
                **processing_stats,
                "global_summary": global_summary
            }
        }

    def review_contract(self, text: str, use_llm: bool = True) -> Dict[str, Any]:
        if not text or not text.strip():
            raise Exception("合同文本为空，无法审查")

        text_length = len(text)

        if text_length > self.long_text_threshold:
            return self._process_long_text(text, use_llm)

        keyword_missing = self._keyword_check(text)

        if use_llm:
            llm_missing = self._llm_review(text)

            combined = []
            seen = set()

            for clause in llm_missing:
                if clause["clause_name"] not in seen:
                    combined.append(clause)
                    seen.add(clause["clause_name"])

            for clause in keyword_missing:
                if clause["clause_name"] not in seen:
                    combined.append({
                        **clause,
                        "suggestion": f"建议添加{clause['clause_name']}条款，{clause['description']}",
                        "importance": "medium"
                    })
                    seen.add(clause["clause_name"])
        else:
            combined = [{
                **c,
                "suggestion": f"建议添加{c['clause_name']}条款，{c['description']}",
                "importance": "medium"
            } for c in keyword_missing]

        return {
            "total_clauses_checked": len(self.KEY_CLAUSES),
            "missing_clauses_count": len(combined),
            "missing_clauses": combined,
            "review_method": "llm_enhanced" if use_llm else "keyword_only",
            "processing_info": {
                "is_long_text": False,
                "text_length": text_length
            }
        }
