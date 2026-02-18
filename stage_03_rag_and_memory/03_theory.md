# 阶段三：RAG 与记忆增强 (RAG & Memory)

本阶段我们将解决 LLM 的两个核心痛点：
1.  **幻觉与知识过期**：LLM 训练数据截止于过去，且不知道你的私有数据。
2.  **有限的上下文**：无法一次性读入几百本书。

解决方案就是 **RAG (Retrieval-Augmented Generation，检索增强生成)**。

## 📖 理论核心

### 1. 什么是 RAG？
RAG = **检索 (Retrieval)** + **生成 (Generation)**。
简单来说，就是考试时的“开卷考试”。
*   **闭卷 (纯 LLM)**：凭借记忆回答，容易记错或不知道。
*   **开卷 (RAG)**：先去书上翻到相关段落 (检索)，然后结合问题和段落写出答案 (生成)。

### 2. RAG 的核心流程
1.  **Indexing (建库)**:
    *   **Load**: 读取 PDF/Word/网页。
    *   **Split**: 把长文章切成小块 (Chunk)，比如每块 500 字。
    *   **Embed**: 把文本块变成向量 (Vector)。例如 "苹果" -> `[0.1, 0.9, -0.3]`。
    *   **Store**: 存入向量数据库 (Vector DB)。
2.  **Retrieval (检索)**:
    *   用户提问 -> 变成向量。
    *   在数据库中查找最相似的向量 (Cosine Similarity)。
    *   取出对应的文本块 (Context)。
3.  **Generation (生成)**:
    *   Prompt: "请根据以下背景知识回答问题：{Context}。问题：{Question}"
    *   LLM 生成答案。

### 3. 关键技术点
*   **Embeddings (向量化)**: 将语义映射到多维空间。意思相近的句子，在空间中距离更近。
    *   **英文模型**: 如 `all-MiniLM-L6-v2`，适合英文内容。
    *   **中文模型**: 如 `shibing624/text2vec-base-chinese`，本项目使用此模型，显著提升中文检索效果。
*   **Vector DB (向量数据库)**: 专门存向量的数据库，如 Chroma, Milvus, Pinecone。
*   **Chunking (切片)**: 切分太小会丢失上下文，切分太大会包含噪音。`RecursiveCharacterTextSplitter` 是最常用的策略，它会优先按段落、句子切分。

---

## 💻 实战项目详解

### 项目 4: 数学建模知识库助手

#### 📂 项目路径
`stage_03_rag_and_memory/project_04_rag_agent/`

#### 🎯 项目目标
构建一个基于《MATLAB数学建模方法与实践》的问答助手。
用户问 "如何用 MATLAB 求解 TSP 问题？"，助手能从书中找到代码示例并解释。

#### 🛠️ 技术栈
*   **PDF 解析**: `PyMuPDF` (fitz) - 相比 pypdf 更快更准确
*   **文本切分**: `langchain-text-splitters`
*   **向量数据库**: `chromadb` (本地轻量级)
*   **Embedding 模型**: `shibing624/text2vec-base-chinese` (中文优化)
*   **LLM**: DeepSeek (via `openai` SDK)

#### 🚀 实现步骤
1.  **环境准备**: 安装 `chromadb`, `PyMuPDF`, `sentence-transformers` 等库。
2.  **数据入库 (`indexer.py`)**:
    *   读取 PDF。
    *   切分成 500 字符的块。
    *   下载并加载中文 Embedding 模型。
    *   存入 ChromaDB (自动计算向量)。
3.  **问答应用 (`rag.py`)**:
    *   接收用户问题。
    *   去 ChromaDB 搜 **Top-5** 相关片段。
    *   组装 Prompt 喂给 LLM。

#### ⚠️ 注意事项
*   **ChromaDB 兼容性**: 在 Windows 上首次运行可能需要下载一些模型文件，请保持网络通畅。
*   **模型下载**: 由于网络原因，HuggingFace 模型下载可能会失败。本项目已配置为强制下载到本地 `model_cache` 目录，并支持断点续传。
*   **PDF 表格**: 简单的 PDF 解析器可能无法完美处理复杂的表格和公式，这是 RAG 的进阶难题 (Layout Analysis)。本项目主要关注文本内容。
