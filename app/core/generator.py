from typing import List, Dict, Any
from app.utils.llm_client import get_llm_client


# Prompt模板
QA_PROMPT = """你是一个长征历史知识问答助手。请基于以下参考资料回答用户的问题。

参考资料：
{context}

用户问题：{question}

请用中文回答，要求：
1. 回答准确，基于参考资料
2. 如果参考资料不足以回答，请说明
3. 在回答末尾标注参考来源

回答：
"""


class AnswerGenerator:
    """回答生成器"""

    def __init__(self):
        self.llm_client = get_llm_client()

    def generate_answer(self, question: str, search_results: List[Dict[str, Any]], mode: str = "auto") -> str:
        """生成回答"""
        if mode == "auto":
            mode = "llm" if self.llm_client.is_available() else "retrieval"

        if mode == "llm":
            return self._generate_llm_answer(question, search_results)
        elif mode == "retrieval":
            return self._generate_retrieval_answer(question, search_results)
        elif mode == "template":
            return self._generate_template_answer(question, search_results)
        else:
            raise ValueError(f"不支持的模式: {mode}")

    def _generate_llm_answer(self, question: str, search_results: List[Dict[str, Any]]) -> str:
        """使用LLM生成回答"""
        context = self._build_context(search_results)
        prompt = QA_PROMPT.format(context=context, question=question)

        try:
            answer = self.llm_client.generate(prompt)
            sources = self._extract_sources(search_results)
            if sources:
                answer += f"\n\n参考来源：\n{sources}"
            return answer
        except Exception:
            return self._generate_retrieval_answer(question, search_results)

    def _generate_retrieval_answer(self, question: str, search_results: List[Dict[str, Any]]) -> str:
        """纯检索模式回答"""
        if not search_results:
            return "抱歉，没有找到相关信息。请尝试换个问题或使用不同的关键词。"

        answer_parts = []
        answer_parts.append(f"根据知识库，找到以下与“{question}”相关的信息：\n")

        for i, result in enumerate(search_results[:3], 1):
            content = result["content"]
            metadata = result.get("metadata", {})
            source = metadata.get("source", "未知来源")
            header = metadata.get("header", "")

            if len(content) > 300:
                content = content[:300] + "..."

            answer_parts.append(f"{i}. {content}")
            if header:
                answer_parts.append(f"   来源：{source} - {header}")
            else:
                answer_parts.append(f"   来源：{source}")
            answer_parts.append("")

        return "\n".join(answer_parts)

    def _generate_template_answer(self, question: str, search_results: List[Dict[str, Any]]) -> str:
        """模板回答"""
        if not search_results:
            return "抱歉，没有找到相关信息。"

        result = search_results[0]
        content = result["content"]
        metadata = result.get("metadata", {})

        if len(content) > 500:
            content = content[:500] + "..."

        answer = f"关于“{question}”：\n\n{content}"

        stage = metadata.get("stage", "")
        topic = metadata.get("topic", "")
        people = metadata.get("people", [])

        if stage or topic or people:
            answer += "\n\n相关信息："
            if stage:
                answer += f"\n- 阶段：{stage}"
            if topic:
                answer += f"\n- 主题：{topic}"
            if people:
                answer += f"\n- 人物：{', '.join(people)}"

        return answer

    def _build_context(self, search_results: List[Dict[str, Any]]) -> str:
        """构建上下文"""
        context_parts = []
        for i, result in enumerate(search_results[:3], 1):
            content = result["content"]
            metadata = result.get("metadata", {})
            source = metadata.get("source", "未知来源")
            context_parts.append(f"[{i}] {content}\n来源：{source}")
        return "\n\n".join(context_parts)

    def _extract_sources(self, search_results: List[Dict[str, Any]]) -> str:
        """提取来源"""
        sources = []
        for result in search_results[:3]:
            metadata = result.get("metadata", {})
            source = metadata.get("source", "未知来源")
            header = metadata.get("header", "")
            if header:
                sources.append(f"- {source} - {header}")
            else:
                sources.append(f"- {source}")
        return "\n".join(sources) if sources else ""
