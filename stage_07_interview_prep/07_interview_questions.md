# AI Agent 开发工程师面试题库 (附参考答案)

> 本文档汇总了 AI Agent 开发领域的常见面试题，涵盖从 LLM 基础、RAG、Agent 原理到 LangGraph、Multi-Agent 框架等核心知识点。所有问题均基于本教程的实战项目经验。

## 📅 第一部分：LLM 基础与 Prompt Engineering

### Q1: 什么是 Context Window (上下文窗口)？如果对话历史超过了窗口限制，该如何处理？
**参考答案**:
*   **定义**: Context Window 是 LLM 在一次推理中能处理的最大 Token 数量（包含输入 Prompt 和输出 Response）。
*   **处理策略**:
    1.  **截断 (Truncation)**: 丢弃最早的对话历史，只保留最近的 N 轮（FIFO）。
    2.  **摘要 (Summarization)**: 使用 LLM 对之前的长对话生成一个摘要，将摘要作为 System Message 的一部分传入。
    3.  **向量检索 (RAG Memory)**: 将历史对话存入向量数据库，根据当前问题检索相关的历史片段。

### Q2: 什么是 Temperature 参数？它如何影响模型的输出？
**参考答案**:
*   **定义**: Temperature 控制生成文本的随机性。
*   **影响**:
    *   **Low Temperature (e.g., 0.1)**: 模型更倾向于选择概率最高的 Token，输出更确定、保守、重复，适合代码生成、数学解题。
    *   **High Temperature (e.g., 0.8)**: 模型会选择概率较低的 Token，输出更具创造性、多样性，适合创意写作、头脑风暴。

### Q3: 如何让 LLM 稳定输出 JSON 格式的数据？
**参考答案**:
1.  **System Prompt 约束**: 明确要求 "Output strictly in JSON format"。
2.  **Few-Shot Examples**: 在 Prompt 中提供 JSON 输入输出的示例。
3.  **JSON Mode**: 调用 API 时设置 `response_format={"type": "json_object"}` (OpenAI/DeepSeek 支持)。
4.  **Function Calling / Tool Use**: 定义一个包含所需 Schema 的 Tool，强制模型调用该 Tool，从而获得结构化参数。
5.  **Pydantic Parser**: 使用 LangChain 的 `PydanticOutputParser` 对输出进行校验和自动修复。

---

## 🛠️ 第二部分：Agent 核心原理

### Q4: 什么是 ReAct 模式？它是如何工作的？
**参考答案**:
*   **定义**: ReAct = Reasoning (推理) + Acting (行动)。
*   **工作流程**:
    1.  **Thought**: Agent 思考当前情况和用户目标。
    2.  **Plan**: 决定下一步采取什么行动（调用哪个工具）。
    3.  **Action**: 执行工具调用（如查询天气 API）。
    4.  **Observation**: 获取工具的返回结果。
    5.  **Loop**: 根据 Observation 再次进行 Thought，直到任务完成。

### Q5: 解释一下 Function Calling (工具调用) 的底层原理。
**参考答案**:
*   **原理**: LLM 本身不能执行代码或联网。Function Calling 是将工具的描述（名称、参数 Schema）作为 Prompt 的一部分传给 LLM。
*   **过程**:
    1.  用户传入 Prompt 和 Tools 定义。
    2.  LLM 分析后，如果认为需要调用工具，会返回一个特殊的结构（如 `tool_calls`），包含函数名和参数 JSON。
    3.  **Client 端** 解析这个响应，执行实际的 Python 函数。
    4.  Client 将函数执行结果封装成 `ToolMessage`，再次传回给 LLM。
    5.  LLM 根据工具结果生成最终回答。

---

## 🧠 第三部分：RAG (检索增强生成)

### Q6: RAG 系统中，如何选择合适的 Chunk Size (切片大小)？
**参考答案**:
*   **权衡**:
    *   **太小**: 可能切断了上下文，导致片段语义不完整。
    *   **太大**: 包含过多噪声，且检索速度变慢，占用更多 Context Window。
*   **策略**:
    *   **固定大小**: 如 500-1000 tokens，配合 Overlap (重叠) 10%-20% 以保持连贯性。
    *   **语义切分**: 基于段落、Markdown 标题或语义相似度进行切分（如 `RecursiveCharacterTextSplitter`）。
    *   **Small-to-Big**: 检索时匹配小片段（句子级），但返回给 LLM 时扩展到其所在的父文档或大窗口。

### Q7: 什么是 RAG 中的 "Lost in the Middle" 现象？如何解决？
**参考答案**:
*   **现象**: LLM 往往更关注 Context 的开头和结尾，而忽略中间的信息。
*   **解决方法**:
    *   **Re-ranking (重排序)**: 检索出 Top-K 文档后，使用 Cross-Encoder 模型对相关性进行精细打分，将最相关的文档放在 Context 的首尾位置。
    *   **Prompt 优化**: 明确告诉 LLM "请仔细阅读所有提供的上下文"。

---

## 🏗️ 第四部分：LangChain & LangGraph

### Q8: 为什么我们需要 LangGraph？它解决了 LangChain Chain 的什么问题？
**参考答案**:
*   **Chain 的局限**: LangChain 的 `Chain` (如 `SequentialChain`) 本质上是有向无环图 (DAG)，流程是线性的，难以处理**循环 (Cycles)** 和复杂的**状态管理**。
*   **LangGraph 的优势**:
    1.  **循环能力**: 允许 Agent 在“思考-执行-反思”之间循环，直到满足条件。
    2.  **State (状态)**: 提供全局 State 对象，在不同 Node 之间持久化传递数据。
    3.  **Fine-grained Control**: 可以精确控制每一步的跳转逻辑（Conditional Edges）。

### Q9: 在 LangGraph 中，`add_messages` reducer 的作用是什么？
**参考答案**:
*   **作用**: 在更新 State 中的 `messages` 列表时，不是覆盖原有列表，而是**追加**新消息。
*   **必要性**: 维护对话历史是 Agent 的核心。如果不使用 `add_messages`，每次节点更新 State 都会清空之前的对话，导致 Agent "失忆"。

---

## 🤖 第五部分：Multi-Agent (多智能体)

### Q10: 常见的 Multi-Agent 协作模式有哪些？
**参考答案**:
1.  **Sequential (顺序流)**: 如 CrewAI 的默认模式，Agent A 完成后传给 Agent B，线性执行。
2.  **Hierarchical (层级式)**: 有一个 Manager Agent 负责任务拆解和派发，Worker Agents 执行后汇报给 Manager。
3.  **Joint Chat (群聊)**: 如 AutoGen，多个 Agent 在一个群组中自由发言，通过路由机制决定下一个发言者。

### Q11: 在多智能体系统中，如何防止 Agent 陷入死循环对话？
**参考答案**:
1.  **Max Turns**: 设置最大对话轮数限制。
2.  **Termination Condition**: 定义明确的终止关键词（如 "TERMINATE"），当检测到该词时强制结束。
3.  **Human-in-the-loop**: 在关键步骤引入人类反馈，人工干预流程。
4.  **Router/Manager**: 引入一个专门的控制 Agent，监控对话进度，发现停滞时主动打断或重定向话题。

---

## 🚀 第六部分：进阶与实战

### Q12: 什么是 MCP (Model Context Protocol)？它解决了什么问题？
**参考答案**:
*   **定义**: Anthropic 提出的一个开放标准，用于连接 AI 模型和本地/远程数据源。
*   **解决的问题**: 解决了每个 AI 应用都需要单独开发适配器来连接 GitHub, Google Drive, Slack 等工具的重复造轮子问题。MCP 提供统一的 Server-Client 协议，实现 "Write Once, Connect Anywhere"。

### Q13: 如何评估一个 Agent 的性能？
**参考答案**:
*   **框架**: 使用 Ragas 或 LangSmith。
*   **指标**:
    *   **Faithfulness (忠实度)**: 回答是否忠实于检索到的上下文（针对 RAG）。
    *   **Answer Relevance (回答相关性)**: 回答是否解决了用户的问题。
    *   **Tool Selection Accuracy**: 是否选择了正确的工具。
    *   **Success Rate**: 完成任务的成功率（通常需要人工或强力模型作为评判者）。
