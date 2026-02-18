# 项目 4：数学建模知识库助手 (RAG) 实战指南

## 📂 项目介绍
本项目实现了一个基于 RAG (检索增强生成) 的问答助手。它能够读取本地的 PDF 书籍《MATLAB数学建模方法与实践》等 30 多个章节文件，并根据书中的内容回答你的问题。

本项目针对中文环境进行了优化，使用了 **Text2Vec** 中文 Embedding 模型，大幅提升了中文检索的准确性。

## 🚀 快速开始

### 1. 确保环境已安装
请确认你已经安装了所有依赖 (我们在教程开始时已经自动安装了)：
```bash
.venv\Scripts\pip install -r requirements.txt
```

### 2. 构建知识库 (Indexing)
这一步会读取 PDF，切分文本，计算向量，并存入 ChromaDB。
**注意**：首次运行会下载 `shibing624/text2vec-base-chinese` 模型 (约 400MB) 到本地 `model_cache` 目录。

运行命令：
```bash
.venv\Scripts\python stage_03_rag_and_memory/project_04_rag_agent/indexer.py
```
**预期输出**：
- ⏳ 正在下载模型... (首次运行)
- 📖 正在读取 PDF...
- ✅ 读取成功，共 X 字符。
- 💾 正在存入数据库...
- 🎉 所有处理完成！共存入 X 个知识片段。

### 3. 启动问答助手 (RAG Agent)
知识库构建完成后，就可以开始提问了。

运行命令：
```bash
.venv\Scripts\python stage_03_rag_and_memory/project_04_rag_agent/rag.py
```

**尝试提问**：
- "这本书主要讲了什么？"
- "如何用 MATLAB 求解线性规划问题？"
- "什么是层次分析法 (AHP)？"
- "什么是排队论？"

## 🧠 核心原理回顾
1.  **Indexing**: `indexer.py` 把书拆成小块，使用 `text2vec-base-chinese` 模型计算向量，存入 ChromaDB。
2.  **Retrieval**: `rag.py` 把你的问题变成向量，去数据库里找最相似的 **5** 个片段 (Top-5)。
3.  **Generation**: 把找到的片段喂给 DeepSeek，让它基于这些片段回答。

## ⚠️ 常见问题
- **ChromaDB 报错**: 如果遇到 SQLite 版本错误，请确保你的 Python 环境正常。
- **下载慢/失败**: `indexer.py` 首次运行时会下载模型。如果下载失败，请确保网络通畅 (推荐开启 VPN)。代码已配置为强制下载到本地 `model_cache` 目录，避免 Windows 缓存问题。
- **模型加载警告**: 启动时可能会看到 `bert.embeddings.position_ids | UNEXPECTED` 的警告，这是正常的，可以忽略。
