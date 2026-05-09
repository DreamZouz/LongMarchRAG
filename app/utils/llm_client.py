from typing import Optional
from config.settings import LLM_PROVIDER, LLM_API_KEY, LLM_MODEL


class LLMClient:
    """LLM客户端封装"""

    def __init__(self, provider: str = LLM_PROVIDER, api_key: str = LLM_API_KEY, model: str = LLM_MODEL):
        self.provider = provider
        self.api_key = api_key
        self.model = model

    def is_available(self) -> bool:
        """检查LLM是否可用"""
        if self.provider == "none" or not self.api_key:
            return False
        return True

    def generate(self, prompt: str, max_tokens: int = 1000) -> str:
        """生成回答"""
        if not self.is_available():
            raise ValueError("LLM不可用，请配置API密钥")

        if self.provider == "openai":
            return self._generate_openai(prompt, max_tokens)
        elif self.provider == "anthropic":
            return self._generate_anthropic(prompt, max_tokens)
        else:
            raise ValueError(f"不支持的LLM提供商: {self.provider}")

    def _generate_openai(self, prompt: str, max_tokens: int) -> str:
        """使用OpenAI生成"""
        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API调用失败: {str(e)}")

    def _generate_anthropic(self, prompt: str, max_tokens: int) -> str:
        """使用Anthropic生成"""
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            raise RuntimeError(f"Anthropic API调用失败: {str(e)}")


# 全局LLM客户端实例
_llm_client = None


def get_llm_client() -> LLMClient:
    """获取全局LLM客户端实例"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
