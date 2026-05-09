import os
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 项目根目录
ROOT_DIR = Path(__file__).parent.parent

# 应用配置
APP_NAME = "长征知识问答系统"
APP_VERSION = "1.0.0"

# 向量数据库配置
CHROMA_DB_PATH = str(ROOT_DIR / "data" / "chroma_db")
COLLECTION_NAME = "long_march_knowledge"

# 嵌入模型配置
EMBEDDING_MODEL = "paraphrase-multilingual-MiniLM-L12-v2"

# 检索配置
TOP_K = 5
SIMILARITY_THRESHOLD = 0.7

# LLM配置
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none")  # openai / anthropic / none
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")

# 数据库配置
SQLITE_DB_PATH = str(ROOT_DIR / "data" / "learning.db")

# 知识库文档路径
KNOWLEDGE_BASE_PATH = str(ROOT_DIR / "data" / "knowledge_base" / "知识库文档汇总版.md")

# GUI配置
WINDOW_TITLE = APP_NAME
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
