import pytest
from app.core.generator import AnswerGenerator


def test_generator_initialization():
    """测试生成器初始化"""
    generator = AnswerGenerator()
    assert generator is not None


def test_generate_retrieval_answer():
    """测试纯检索模式回答"""
    generator = AnswerGenerator()

    # 模拟检索结果
    search_results = [
        {
            "content": "遵义会议是长征的转折点，确立了毛泽东的领导地位。",
            "metadata": {"source": "知识库文档汇总版.md", "header": "三、重点事迹"},
            "distance": 0.3
        }
    ]

    answer = generator.generate_answer("遵义会议的意义是什么", search_results, mode="retrieval")
    assert "遵义会议" in answer
    assert "参考来源" in answer or "来源" in answer


def test_generate_template_answer():
    """测试模板回答"""
    generator = AnswerGenerator()

    # 模拟检索结果
    search_results = [
        {
            "content": "遵义会议是长征的转折点，确立了毛泽东的领导地位。",
            "metadata": {"source": "知识库文档汇总版.md", "header": "三、重点事迹"},
            "distance": 0.3
        }
    ]

    answer = generator.generate_answer("遵义会议的意义是什么", search_results, mode="template")
    assert len(answer) > 0
