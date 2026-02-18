# 阶段一：大模型交互与 Prompt Engineering 基础

## 📖 理论核心

### 1. 什么是 LLM (Large Language Model)
大语言模型（LLM）本质上是一个**概率预测机器**。给定一串文本（Context），它会预测下一个最可能出现的 Token（字/词）。
*   **Transformer 架构**: 现代 LLM 的基石。它通过 Self-Attention（自注意力机制）来理解文本中词与词之间的长距离依赖关系。
*   **Tokenization**: 模型看不懂中文或英文，它只能看懂数字。Tokenizer 将文本切分为 Token（例如 "AI Agent" 可能被切分为 ["AI", " Agent"]）。
    *   *注意*: 中文通常 1 个字 ≈ 1-2 tokens，英文 1 个单词 ≈ 1.3 tokens。

### 2. 关键参数详解
调用 API 时，有几个参数直接决定了模型的表现：

| 参数 | 含义 | 建议值 |
| :--- | :--- | :--- |
| **Temperature** | **随机性**。值越高 (0.8-1.0)，回答越有创意但越不可控；值越低 (0.0-0.2)，回答越保守、确定。 | 写代码/提取数据: `0` <br> 聊天/创作: `0.7+` |
| **Top-P** | **核采样**。只在概率累加最高的 P% 词表中采样。与 Temperature 类似，通常二选一调节。 | 一般默认 `1.0` |
| **Max Tokens** | **输出限制**。限制模型生成的最大长度，防止它废话连篇消耗预算。 | 根据需求设定 |
| **Context Window** | **上下文窗口**。模型能“记住”的 Token 总量 (输入+输出)。超过这个限制，旧的记忆会被截断。 | 关注模型规格 (如 128k) |

### 3. Prompt Engineering (提示工程)
如何让模型更聪明？

#### 3.1 Zero-shot vs Few-shot
*   **Zero-shot (零样本)**: 直接问。
    > "把这句话翻译成英文：你好。"
*   **Few-shot (少样本)**: 给它几个例子，让它照猫画虎。效果通常比 Zero-shot 好得多。
    > "把中文翻译成英文。
    > 苹果 -> Apple
    > 香蕉 -> Banana
    > 你好 -> "

#### 3.2 Chain of Thought (CoT - 思维链)
让模型在给出最终答案前，先打印出思考过程。这能显著提高逻辑推理的准确率。
*   *Prompt*: "请一步步思考 (Let's think step by step)"。
*   *原理*: 类似于人类做数学题写草稿，把复杂问题拆解为简单步骤。

### 4. 结构化输出 (Structured Output)
在开发 Agent 时，我们需要模型输出 **JSON** 格式，以便程序解析，而不是自然语言。
这是 **Tool Use (工具调用)** 的基础。如果模型不能稳定输出 JSON，Agent 就无法准确调用函数。

*   **JSON Mode**: 许多 API (如 DeepSeek/OpenAI) 支持强制输出 JSON。
    *   *Python 代码*: `response_format={ "type": "json_object" }`
*   **Prompt 技巧**:
    > "你是一个数据提取助手。请从文本中提取信息，并**仅**输出 JSON 格式，不要包含任何其他废话。格式如下：{...}"

---

## 💻 实战项目概览

每个项目的详细说明文档（`project_XX_guide.md`）已存放在各自的文件夹中。

### 项目 1: 命令行智能聊天机器人
*   **路径**: `stage_01_llm_basics/project_01_chatbot/`
*   **目标**: 熟悉 API 调用，理解 Context Window (通过列表维护历史) 和 Streaming (流式输出)。
*   **说明文档**: [project_01_guide.md](stage_01_llm_basics/project_01_chatbot/project_01_guide.md)

### 项目 2: 智能简历结构化提取工具
*   **路径**: `stage_01_llm_basics/project_02_resume_extractor/`
*   **目标**: 掌握 JSON Mode 和 System Prompt 的设计，利用 Pydantic 将非结构化文本转化为结构化数据。
*   **说明文档**: [project_02_guide.md](stage_01_llm_basics/project_02_resume_extractor/project_02_guide.md)
