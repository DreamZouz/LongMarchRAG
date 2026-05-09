from typing import Dict, Any
from app.utils.llm_client import get_llm_client
from app.utils.embedding import get_embedding_model

SCORING_PROMPT = """你是一位历史知识考试评分老师。请根据参考答案对学生的回答进行评分。

题目：{question}
参考答案：{reference}
学生回答：{user_answer}

请从以下维度评分（总分100分）：
1. 关键知识点覆盖（50分）：学生回答中包含了多少参考答案中的关键信息
2. 理解准确性（30分）：学生对历史事件的理解是否准确
3. 表达完整性（20分）：回答是否通顺、完整

请按以下格式回复：
分数：XX分
评语：（简要说明扣分原因）
"""


class EssayScorer:
    """简答题评分器"""

    def __init__(self):
        self.llm_client = get_llm_client()
        self.embedding_model = None

    def score_answer(self, question: str, user_answer: str, reference: str) -> Dict[str, Any]:
        """对简答题评分，返回 {score, feedback, reference_answer, mode}"""
        if self.llm_client.is_available():
            return self._score_with_llm(question, user_answer, reference)
        else:
            return self._score_with_embedding(user_answer, reference)

    def _score_with_llm(self, question: str, user_answer: str, reference: str) -> Dict[str, Any]:
        """使用LLM评分"""
        prompt = SCORING_PROMPT.format(
            question=question,
            reference=reference,
            user_answer=user_answer
        )

        try:
            response = self.llm_client.generate(prompt, max_tokens=500)
            score = self._parse_score(response)
            return {
                "score": score,
                "feedback": response,
                "reference_answer": reference,
                "mode": "llm"
            }
        except Exception:
            return self._score_with_embedding(user_answer, reference)

    def _score_with_embedding(self, user_answer: str, reference: str) -> Dict[str, Any]:
        """使用嵌入模型语义相似度评分"""
        if self.embedding_model is None:
            self.embedding_model = get_embedding_model()

        user_vec = self.embedding_model.encode_single(user_answer)
        ref_vec = self.embedding_model.encode_single(reference)

        # 余弦相似度
        import numpy as np
        similarity = np.dot(user_vec, ref_vec) / (np.linalg.norm(user_vec) * np.linalg.norm(ref_vec))

        # 相似度映射到分数：0.3以下=0分，0.8以上=100分
        score = max(0, min(100, int((similarity - 0.3) / 0.5 * 100)))

        feedback = f"语义相似度: {similarity:.2f}\n"
        if score >= 80:
            feedback += "回答很好地覆盖了参考答案的核心内容。"
        elif score >= 60:
            feedback += "回答基本涵盖了主要知识点，但部分关键信息缺失。"
        elif score >= 40:
            feedback += "回答包含部分正确信息，但遗漏了较多关键内容。"
        else:
            feedback += "回答与参考答案差距较大，建议重新学习相关知识。"

        return {
            "score": score,
            "feedback": feedback,
            "reference_answer": reference,
            "mode": "embedding"
        }

    def _parse_score(self, response: str) -> int:
        """从LLM回复中解析分数"""
        import re
        match = re.search(r'(\d{1,3})\s*分', response)
        if match:
            return min(100, int(match.group(1)))
        return 60
