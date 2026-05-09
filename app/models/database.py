import chromadb
import sqlite3
from datetime import datetime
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

        # 添加过滤条件（ChromaDB多条件需用$and包装）
        if where:
            if len(where) > 1:
                query_params["where"] = {"$and": [{k: v} for k, v in where.items()]}
            else:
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


class LearningDatabase:
    """学习记录数据库"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._initialize_tables()

    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize_tables(self):
        """初始化数据库表"""
        conn = self._get_connection()
        cursor = conn.cursor()

        # 问答历史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS qa_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                sources TEXT,
                mode TEXT DEFAULT 'auto',
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 测验记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quiz_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_type VARCHAR(50),
                total_questions INTEGER,
                correct_answers INTEGER,
                score INTEGER,
                details TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 学习统计表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS learning_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                total_time INTEGER DEFAULT 0,
                qa_count INTEGER DEFAULT 0,
                quiz_count INTEGER DEFAULT 0,
                total_score INTEGER DEFAULT 0,
                stages_covered TEXT,
                topics_covered TEXT,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 初始化统计记录
        cursor.execute('SELECT COUNT(*) FROM learning_stats')
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO learning_stats (total_time, qa_count, quiz_count, total_score, stages_covered, topics_covered)
                VALUES (0, 0, 0, 0, '[]', '[]')
            ''')

        conn.commit()
        conn.close()

    def add_qa_record(self, question: str, answer: str, sources: str = "", mode: str = "auto"):
        """添加问答记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO qa_history (question, answer, sources, mode)
            VALUES (?, ?, ?, ?)
        ''', (question, answer, sources, mode))

        # 更新统计
        cursor.execute('''
            UPDATE learning_stats SET qa_count = qa_count + 1, last_updated = ?
        ''', (datetime.now(),))

        conn.commit()
        conn.close()

    def add_quiz_record(self, quiz_type: str, total_questions: int, correct_answers: int, score: int, details: str = ""):
        """添加测验记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO quiz_history (quiz_type, total_questions, correct_answers, score, details)
            VALUES (?, ?, ?, ?, ?)
        ''', (quiz_type, total_questions, correct_answers, score, details))

        # 更新统计
        cursor.execute('''
            UPDATE learning_stats SET quiz_count = quiz_count + 1, total_score = total_score + ?, last_updated = ?
        ''', (score, datetime.now()))

        conn.commit()
        conn.close()

    def get_qa_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取问答历史"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM qa_history ORDER BY timestamp DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_quiz_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """获取测验历史"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM quiz_history ORDER BY timestamp DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_learning_stats(self) -> Dict[str, Any]:
        """获取学习统计"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM learning_stats LIMIT 1')
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else {}

    def update_learning_time(self, seconds: int):
        """更新学习时间"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE learning_stats SET total_time = total_time + ?, last_updated = ?
        ''', (seconds, datetime.now()))
        conn.commit()
        conn.close()
