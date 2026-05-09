# 长征知识问答系统

基于 RAG（检索增强生成）技术的长征历史知识问答系统，支持智能问答、知识测验、语义搜索和学习统计等功能。

## 功能特性

- **智能问答**：输入长征相关问题，系统从知识库中检索相关内容并生成回答
- **知识测验**：基于知识库内容自动生成选择题，支持答题和错题回顾
- **语义搜索**：使用向量检索技术，支持自然语言搜索知识库内容
- **学习统计**：记录学习进度，展示答题正确率和知识掌握情况

## 安装指南

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 加载知识库

首次使用前，需要将知识库文档加载到向量数据库：

```bash
python scripts/load_knowledge_base.py
```

### 3. 运行程序

```bash
python run.py
```

## 配置说明

### LLM 配置（可选）

系统默认使用本地检索模式，无需配置 LLM。如需使用 LLM 增强回答质量，可配置以下环境变量：

在项目根目录创建 `.env` 文件：

```env
LLM_PROVIDER=openai          # 支持 openai / anthropic / none
LLM_API_KEY=your_api_key     # API 密钥
LLM_MODEL=gpt-4              # 模型名称
```

### 其他配置

编辑 `config/settings.py` 可调整以下参数：

- `TOP_K`：检索返回的文档数量（默认 5）
- `SIMILARITY_THRESHOLD`：相似度阈值（默认 0.3）
- `EMBEDDING_MODEL`：嵌入模型名称

## 目录结构

```
RAG-Agent/
├── app/                    # 应用主代码
│   ├── core/              # 核心功能
│   │   ├── chunker.py     # 文档分块
│   │   ├── retriever.py   # 检索器
│   │   └── generator.py   # 回答生成器
│   ├── gui/               # 图形界面
│   │   ├── main_window.py # 主窗口
│   │   ├── qa_widget.py   # 问答界面
│   │   ├── quiz_widget.py # 测验界面
│   │   ├── search_widget.py # 搜索界面
│   │   └── stats_widget.py # 统计界面
│   ├── models/            # 数据模型
│   │   └── database.py    # 数据库操作
│   ├── utils/             # 工具模块
│   │   ├── embedding.py   # 嵌入工具
│   │   └── llm_client.py  # LLM 客户端
│   └── main.py            # 应用入口
├── config/                # 配置文件
│   └── settings.py        # 系统配置
├── data/                  # 数据目录
│   ├── knowledge_base/    # 知识库文档
│   └── chroma_db/         # 向量数据库
├── scripts/               # 脚本工具
│   └── load_knowledge_base.py
├── tests/                 # 测试文件
├── run.py                 # 启动脚本
├── build.py               # 打包脚本
├── requirements.txt       # 依赖列表
└── README.md              # 项目说明
```

## 使用说明

### 智能问答

1. 切换到「智能问答」标签页
2. 在输入框中输入长征相关问题
3. 点击「提问」或按回车键
4. 系统将检索知识库并生成回答

### 知识测验

1. 切换到「知识测验」标签页
2. 点击「开始测验」生成题目
3. 选择答案后点击「下一题」
4. 测验结束后可查看成绩和错题解析

### 语义搜索

1. 切换到「语义搜索」标签页
2. 输入搜索关键词或自然语言描述
3. 系统将返回相关度最高的知识库内容

### 学习统计

1. 切换到「学习统计」标签页
2. 查看历史答题记录和正确率
3. 了解知识掌握薄弱点

## 打包发布

使用 PyInstaller 打包为可执行文件：

```bash
python build.py
```

打包后的可执行文件位于 `dist/` 目录。

## 常见问题

### Q: 运行时提示找不到模块

A: 确保在项目根目录下运行，且已安装所有依赖：`pip install -r requirements.txt`

### Q: 知识库加载失败

A: 检查 `data/knowledge_base/` 目录下是否存在知识库文档文件，确保文件编码为 UTF-8。

### Q: 向量数据库报错

A: 删除 `data/chroma_db/` 目录后重新运行 `python scripts/load_knowledge_base.py`。

### Q: LLM 回答不可用

A: LLM 功能为可选配置。不配置时系统仅返回检索结果。如需使用，请在 `.env` 文件中配置正确的 API 密钥。

### Q: 打包后运行报错

A: 确保 `data/` 和 `config/` 目录已正确打包。可尝试删除 `build/` 和 `dist/` 目录后重新打包。

## 技术栈

- Python 3.8+
- PyQt5（GUI 框架）
- ChromaDB（向量数据库）
- Sentence Transformers（文本嵌入）
- OpenAI / Anthropic SDK（LLM 接口，可选）
