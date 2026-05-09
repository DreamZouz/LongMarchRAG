import chromadb
from typing import List, Dict, Any, Optional
from app.utils.embedding import get_embedding_model


class VectorDatabase:
    """向量数据库封装"""

    def __init__(self, db_path: str, collection_name: str = "long_march_knowledge"):
        self.db_path = db_path
        self.collection_name = collection_name
        self.client = None
        self.collection = None
        self.embedding_model = get_embedding_model()
        self._initialize()

    def _initialize(self):
        """初始化ChromaDB客户端和集合"""
        self.client = chromadb.PersistentClient(path=self.db_path)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False

    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]], ids: List[str]):
        """添加文档到数据库"""
        if not (len(documents) == len(metadatas) == len(ids)):
            raise ValueError(
                f"Length mismatch: documents={len(documents)}, metadatas={len(metadatas)}, ids={len(ids)}"
            )
        # 生成嵌入向量
        embeddings = self.embedding_model.encode(documents)

        # 添加到集合
        self.collection.add(
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
            ids=ids
        )

    def search(self, query: str, n_results: int = 5, where: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """搜索相似文档"""
        # 生成查询向量
        query_embedding = self.embedding_model.encode_single(query)

        # 构建查询参数
        query_params = {
            "query_embeddings": [query_embedding.tolist()],
            "n_results": n_results
        }

        # 添加过滤条件
        if where:
            query_params["where"] = where

        # 执行搜索
        results = self.collection.query(**query_params)

        # 格式化结果
        formatted_results = []
        if results and results["documents"] and results["documents"][0]:
            for i in range(len(results["documents"][0])):
                formatted_results.append({
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                    "id": results["ids"][0][i] if results["ids"] else ""
                })

        return formatted_results

    def get_collection_count(self) -> int:
        """获取集合中的文档数量"""
        return self.collection.count()

    def delete_collection(self):
        """删除集合"""
        self.client.delete_collection(self.collection_name)

    def reset(self):
        """重置数据库"""
        self.delete_collection()
        self._initialize()

    def close(self):
        """关闭数据库连接，释放资源"""
        if self.client is not None:
            self.client.close()
        self.client = None
        self.collection = None
