from sentence_transformers import SentenceTransformer
from typing import List
import numpy as np


class EmbeddingModel:
    """嵌入模型封装"""

    def __init__(self, model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
        self.model_name = model_name
        self.model = None

    def load_model(self):
        """加载模型"""
        if self.model is None:
            print(f"正在加载嵌入模型: {self.model_name}...")
            self.model = SentenceTransformer(self.model_name)
            print("模型加载完成")

    def encode(self, texts: List[str], show_progress: bool = False) -> np.ndarray:
        """将文本编码为向量"""
        if self.model is None:
            self.load_model()
        return self.model.encode(texts, show_progress_bar=show_progress)

    def encode_single(self, text: str) -> np.ndarray:
        """将单个文本编码为向量"""
        if self.model is None:
            self.load_model()
        return self.model.encode([text])[0]


# 全局嵌入模型实例
_embedding_model = None


def get_embedding_model() -> EmbeddingModel:
    """获取全局嵌入模型实例"""
    global _embedding_model
    if _embedding_model is None:
        from config.settings import EMBEDDING_MODEL
        _embedding_model = EmbeddingModel(EMBEDDING_MODEL)
    return _embedding_model
