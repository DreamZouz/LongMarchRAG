import pytest
import tempfile
from pathlib import Path
from app.core.retriever import Retriever
from app.models.database import VectorDatabase

def test_retriever_initialization():
    """测试检索器初始化"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            retriever = Retriever(db)
            assert retriever is not None

def test_retrieve():
    """测试检索功能"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            # 添加测试数据
            documents = [
                "遵义会议是长征的转折点，确立了毛泽东的领导地位",
                "湘江战役是长征中最惨烈的战役，红军损失惨重",
                "飞夺泸定桥是长征中的著名战斗，粉碎了蒋介石的企图"
            ]
            metadatas = [
                {"stage": "长征转折阶段", "topic": "会议", "people": ["毛泽东"]},
                {"stage": "长征失利阶段", "topic": "战役"},
                {"stage": "长征转折阶段", "topic": "战斗"}
            ]
            ids = ["doc1", "doc2", "doc3"]

            db.add_documents(documents, metadatas, ids)

            # 检索
            retriever = Retriever(db)
            results = retriever.retrieve("遵义会议的意义是什么")
            assert len(results) > 0
            assert any("遵义会议" in r["content"] for r in results)

def test_retrieve_with_stage_filter():
    """测试带阶段过滤的检索"""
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

            # 带阶段过滤检索
            retriever = Retriever(db)
            results = retriever.retrieve("湘江战役的惨烈程度", stage="长征失利阶段")
            assert len(results) > 0
            assert all(r.get("metadata", {}).get("stage") == "长征失利阶段" for r in results)

def test_retrieve_with_people_filter():
    """测试带人物过滤的检索"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            documents = [
                "遵义会议确立了毛泽东的领导地位",
                "湘江战役是长征中最惨烈的战役",
                "飞夺泸定桥是长征中的著名战斗"
            ]
            metadatas = [
                {"stage": "长征转折阶段", "topic": "会议", "people": ["毛泽东"]},
                {"stage": "长征失利阶段", "topic": "战役", "people": ["林彪"]},
                {"stage": "长征转折阶段", "topic": "战斗", "people": ["毛泽东", "林彪"]}
            ]
            ids = ["doc1", "doc2", "doc3"]

            db.add_documents(documents, metadatas, ids)

            retriever = Retriever(db)
            results = retriever.retrieve("遵义会议", people="毛泽东")
            assert len(results) > 0
            assert all("毛泽东" in r.get("metadata", {}).get("people", []) for r in results)

def test_retrieve_by_stage():
    """测试按阶段检索的便捷方法"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            documents = [
                "遵义会议是长征的转折点",
                "湘江战役是长征中最惨烈的战役"
            ]
            metadatas = [
                {"stage": "长征转折阶段", "topic": "会议"},
                {"stage": "长征失利阶段", "topic": "战役"}
            ]
            ids = ["doc1", "doc2"]

            db.add_documents(documents, metadatas, ids)

            retriever = Retriever(db)
            results = retriever.retrieve_by_stage("长征转折阶段", query="遵义会议")
            assert len(results) > 0
            assert all(r.get("metadata", {}).get("stage") == "长征转折阶段" for r in results)

def test_retrieve_by_topic():
    """测试按主题检索的便捷方法"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_chroma_db"
        with VectorDatabase(str(db_path)) as db:
            documents = [
                "遵义会议是长征的转折点",
                "湘江战役是长征中最惨烈的战役"
            ]
            metadatas = [
                {"stage": "长征转折阶段", "topic": "会议"},
                {"stage": "长征失利阶段", "topic": "战役"}
            ]
            ids = ["doc1", "doc2"]

            db.add_documents(documents, metadatas, ids)

            retriever = Retriever(db)
            results = retriever.retrieve_by_topic("战役", query="湘江战役")
            assert len(results) > 0
            assert all(r.get("metadata", {}).get("topic") == "战役" for r in results)
