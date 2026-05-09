from typing import List, Dict, Any, Optional
from app.models.database import VectorDatabase
from config.settings import TOP_K, SIMILARITY_THRESHOLD


class Retriever:
    """检索器"""

    def __init__(self, db: VectorDatabase):
        self.db = db

    def retrieve(self, query: str, n_results: int = TOP_K,
                 stage: Optional[str] = None,
                 topic: Optional[str] = None,
                 people: Optional[str] = None) -> List[Dict[str, Any]]:
        """检索相关文档"""
        # 构建过滤条件
        where = {}
        if stage:
            where["stage"] = stage
        if topic:
            where["topic"] = topic

        # 执行搜索
        results = self.db.search(query, n_results=n_results, where=where if where else None)

        # 如果指定了人物，进一步过滤
        if people:
            results = [r for r in results if people in r.get("metadata", {}).get("people", [])]

        # 过滤低相似度结果
        # 注：此处假设 ChromaDB 返回的是余弦距离（cosine distance），
        # 相似度 = 1 - distance，因此阈值比较适用于余弦度量。
        filtered_results = [
            r for r in results
            if (1 - r.get("distance", 1)) >= SIMILARITY_THRESHOLD
        ]

        return filtered_results

    def retrieve_by_stage(self, stage: str, n_results: int = TOP_K,
                          query: str = "") -> List[Dict[str, Any]]:
        """按阶段检索，可选传入 query 进行语义搜索"""
        return self.retrieve(query, n_results=n_results, stage=stage)

    def retrieve_by_topic(self, topic: str, n_results: int = TOP_K,
                          query: str = "") -> List[Dict[str, Any]]:
        """按主题检索，可选传入 query 进行语义搜索"""
        return self.retrieve(query, n_results=n_results, topic=topic)

    def retrieve_by_people(self, people: str, n_results: int = TOP_K,
                           query: str = "") -> List[Dict[str, Any]]:
        """按人物检索，可选传入 query 进行语义搜索"""
        return self.retrieve(query, n_results=n_results, people=people)
