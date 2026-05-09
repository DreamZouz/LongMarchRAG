# scripts/load_knowledge_base.py
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.chunker import DocumentChunker
from app.models.database import VectorDatabase
from config.settings import KNOWLEDGE_BASE_PATH, CHROMA_DB_PATH, COLLECTION_NAME


def sanitize_metadata(metadata: dict) -> dict:
    """清理元数据，确保ChromaDB兼容"""
    sanitized = {}
    for key, value in metadata.items():
        if isinstance(value, list):
            # ChromaDB不支持列表类型，转换为逗号分隔的字符串
            sanitized[key] = ",".join(str(v) for v in value) if value else ""
        elif value is None:
            sanitized[key] = ""
        else:
            sanitized[key] = value
    return sanitized


def load_knowledge_base():
    """加载知识库到向量数据库"""
    print("=" * 50)
    print("长征知识问答系统 - 知识库加载")
    print("=" * 50)

    # 检查知识库文件是否存在
    kb_path = Path(KNOWLEDGE_BASE_PATH)
    if not kb_path.exists():
        print(f"错误：知识库文件不存在: {kb_path}")
        return

    # 读取知识库文档
    print(f"\n[1/4] 读取知识库文档: {kb_path}")
    with open(kb_path, 'r', encoding='utf-8') as f:
        content = f.read()
    print(f"文档大小: {len(content)} 字符")

    # 文档分块
    print("\n[2/4] 文档分块...")
    chunker = DocumentChunker()
    chunks = chunker.chunk_document(content, source=kb_path.name)
    print(f"分块数量: {len(chunks)}")

    # 初始化向量数据库
    print("\n[3/4] 初始化向量数据库...")
    with VectorDatabase(CHROMA_DB_PATH, COLLECTION_NAME) as db:
        # 准备数据
        documents = [chunk["content"] for chunk in chunks]
        metadatas = [sanitize_metadata(chunk["metadata"]) for chunk in chunks]
        ids = [f"chunk_{i:04d}" for i in range(len(chunks))]

        # 添加到数据库
        print("\n[4/4] 添加文档到向量数据库...")
        db.add_documents(documents, metadatas, ids)

        # 验证
        count = db.get_collection_count()
        print(f"\n加载完成！数据库中共有 {count} 个文档")

        # 测试检索
        print("\n测试检索...")
        test_queries = [
            "遵义会议",
            "湘江战役",
            "毛泽东"
        ]
        for query in test_queries:
            results = db.search(query, n_results=1)
            if results:
                print(f"  查询 '{query}': 找到 {len(results)} 条结果")
            else:
                print(f"  查询 '{query}': 未找到结果")

    print("\n" + "=" * 50)
    print("知识库加载完成！")
    print("=" * 50)


if __name__ == "__main__":
    try:
        load_knowledge_base()
    except Exception as e:
        print(f"\n加载失败: {e}", file=sys.stderr)
        sys.exit(1)
