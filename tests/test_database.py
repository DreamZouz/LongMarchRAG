import pytest
import tempfile
from pathlib import Path
from app.models.database import VectorDatabase


def test_vector_database_initialization():
    """测试向量数据库初始化"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            assert db is not None
            assert db.collection is not None


def test_add_documents():
    """测试添加文档"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            documents = ["这是一段测试文本", "这是另一段测试文本"]
            metadatas = [{"source": "test.md"}, {"source": "test.md"}]
            ids = ["doc1", "doc2"]

            db.add_documents(documents, metadatas, ids)

            # 验证添加成功
            assert db.get_collection_count() == 2
            results = db.search("测试文本", n_results=2)
            assert len(results) == 2
            assert any("测试文本" in r["content"] for r in results)


def test_search():
    """测试搜索功能"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            # 添加测试数据
            documents = [
                "遵义会议是长征的转折点",
                "湘江战役是长征中最惨烈的战役",
                "飞夺泸定桥是长征中的著名战斗"
            ]
            metadatas = [
                {"stage": "长征转折阶段", "topic": "会议"},
                {"stage": "长征失利阶段", "topic": "战役"},
                {"stage": "长征转折阶段", "topic": "战斗"}
            ]
            ids = ["doc1", "doc2", "doc3"]

            db.add_documents(documents, metadatas, ids)

            # 搜索
            results = db.search("遵义会议", n_results=1)
            assert len(results) > 0
            assert "遵义会议" in results[0]["content"]


def test_search_with_filter():
    """测试带过滤条件的搜索"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            # 添加测试数据
            documents = [
                "遵义会议是长征的转折点",
                "湘江战役是长征中最惨烈的战役",
                "飞夺泸定桥是长征中的著名战斗"
            ]
            metadatas = [
                {"stage": "长征转折阶段", "topic": "会议"},
                {"stage": "长征失利阶段", "topic": "战役"},
                {"stage": "长征转折阶段", "topic": "战斗"}
            ]
            ids = ["doc1", "doc2", "doc3"]

            db.add_documents(documents, metadatas, ids)

            # 带过滤条件搜索
            results = db.search("战役", n_results=10, where={"stage": "长征失利阶段"})
            assert len(results) > 0
            assert all(r["metadata"]["stage"] == "长征失利阶段" for r in results)
