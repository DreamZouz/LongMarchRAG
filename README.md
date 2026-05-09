# 长征知识问答系统

基于 RAG（检索增强生成）技术的红军长征历史知识智能学习平台。采用 PyQt5 桌面应用，支持智能问答、知识测验、语义搜索和学习统计。

## 功能特性

- **智能问答**：输入长征相关问题，系统从知识库中检索相关内容并生成回答，支持 LLM 增强
- **知识测验**：30 道预置题目（选择/填空/判断/简答），支持自定义题型数量，简答题语义评分
- **语义搜索**：基于向量检索的自然语言搜索，支持按阶段和主题过滤，Markdown 渲染展示
- **学习统计**：记录学习时长、问答次数、测验成绩，可视化展示学习进度
- **响应式界面**：窗口自适应缩放，字体随窗口大小动态调整，自动最大化启动

## 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        PyQt5 桌面应用                            │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │ 智能问答  │ │ 知识测验  │ │ 知识检索  │ │ 学习统计  │           │
│  │QAWidget  │ │QuizWidget│ │SearchWid.│ │StatsWidget│          │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘           │
│       │             │            │             │                 │
│  ┌────┴─────────────┴────────────┴─────────────┘                │
│  │                    MainWindow (主题/缩放)                      │
│  └──────────────────────────┬───────────────────────────────────┘
├─────────────────────────────┼───────────────────────────────────┤
│                      核心业务层                                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │ Retriever│ │Generator │ │EssayScorer│ │QuestionBank│          │
│  │  检索器   │ │ 回答生成  │ │ 简答评分  │ │  题库管理  │          │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────────┘           │
│       │             │            │                               │
├───────┼─────────────┼────────────┼───────────────────────────────┤
│       │        数据与模型层       │                               │
│  ┌────┴─────┐ ┌─────┴────┐ ┌────┴─────┐                        │
│  │VectorDB  │ │LLM Client│ │Embedding │                        │
│  │ ChromaDB │ │OpenAI/...│ │SentenceTF│                        │
│  └──────────┘ └──────────┘ └──────────┘                        │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐                        │
│  │Document  │ │LearningDB│ │ Markdown  │                        │
│  │ Chunker  │ │  SQLite  │ │ Renderer  │                        │
│  └──────────┘ └──────────┘ └──────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

**数据流：** 用户提问 → Retriever 在 ChromaDB 中语义检索 → Generator 结合检索结果生成回答（LLM 或模板模式）

## 安装与运行

### 环境要求

- Python 3.8+
- Windows / macOS / Linux

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 加载知识库

首次使用前，将知识库文档加载到向量数据库：

```bash
python scripts/load_knowledge_base.py
```

### 3. 启动应用

```bash
python run.py
```

## 配置说明

### LLM 配置（可选）

系统默认使用本地检索模式，无需 LLM。如需增强回答质量，在项目根目录创建 `.env` 文件：

```env
LLM_PROVIDER=openai      # openai / anthropic / none
LLM_API_KEY=your_key     # API 密钥
LLM_MODEL=gpt-4          # 模型名称
```

不配置 LLM 时，简答题评分自动使用嵌入模型的语义相似度进行打分。

### 其他配置

编辑 `config/settings.py` 可调整：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `TOP_K` | 5 | 检索返回文档数量 |
| `SIMILARITY_THRESHOLD` | 0.3 | 相似度阈值 |
| `EMBEDDING_MODEL` | paraphrase-multilingual-MiniLM-L12-v2 | 嵌入模型 |

## 目录结构

```
RAG-Agent/
├── app/                          # 应用代码
│   ├── core/                     # 核心业务
│   │   ├── chunker.py            # 文档分块与元数据提取
│   │   ├── retriever.py          # 向量检索器
│   │   ├── generator.py          # 回答生成器（LLM/检索/模板）
│   │   ├── question_bank.py      # 题库管理
│   │   └── essay_scorer.py       # 简答题评分（LLM/嵌入）
│   ├── gui/                      # 图形界面
│   │   ├── main_window.py        # 主窗口（响应式缩放）
│   │   ├── qa_widget.py          # 智能问答
│   │   ├── quiz_widget.py        # 知识测验
│   │   ├── search_widget.py      # 知识检索
│   │   ├── stats_widget.py       # 学习统计
│   │   ├── theme.py              # 主题样式与图标
│   │   └── logo.png              # 应用图标
│   ├── models/
│   │   └── database.py           # ChromaDB + SQLite 封装
│   ├── utils/
│   │   ├── embedding.py          # 嵌入模型（Sentence Transformers）
│   │   ├── llm_client.py         # LLM 客户端（OpenAI/Anthropic）
│   │   └── markdown_renderer.py  # Markdown → HTML 渲染
│   └── main.py                   # 应用入口
├── config/
│   └── settings.py               # 全局配置
├── data/
│   ├── knowledge_base/           # 知识库 Markdown 文档
│   └── question_bank.json        # 题库（30题）
├── scripts/
│   └── load_knowledge_base.py    # 知识库加载脚本
├── tests/                        # 单元测试
├── run.py                        # 启动脚本
├── build.py                      # PyInstaller 打包脚本
├── requirements.txt              # 依赖列表
└── README.md
```

## 测试

```bash
python -m pytest tests/ -v
```

## 技术栈

| 组件 | 技术 |
|------|------|
| GUI | PyQt5 |
| 向量数据库 | ChromaDB |
| 文本嵌入 | Sentence Transformers (paraphrase-multilingual-MiniLM-L12-v2) |
| LLM 接口 | OpenAI / Anthropic SDK（可选） |
| 本地数据库 | SQLite |
| 文档渲染 | Python-Markdown |

## 打包发布

```bash
python build.py
```

打包后的可执行文件位于 `dist/` 目录。

## 常见问题

**运行时提示找不到模块** → 确保在项目根目录运行，且已安装依赖：`pip install -r requirements.txt`

**知识库加载失败** → 检查 `data/knowledge_base/` 下是否存在文档，确保编码为 UTF-8

**向量数据库报错** → 删除 `data/chroma_db/` 后重新运行 `python scripts/load_knowledge_base.py`

**LLM 不可用** → LLM 为可选功能。不配置时系统使用检索模式返回结果，简答题使用嵌入相似度评分

## 许可证

MIT License
