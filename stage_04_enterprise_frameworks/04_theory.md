# 阶段四：企业级开发框架 LangChain & LangGraph

> **阶段目标**：进入现代 Agent 开发模式。本阶段我们将掌握两个核心武器：
> 1.  **LangChain Core (LCEL)**: 用于构建高效的单一任务链（如：Prompt + LLM + Parser）。
> 2.  **LangGraph**: 用于构建复杂、有状态、多步骤循环的 Agent 系统（如：Plan -> Execute -> Reflect）。

---

## 1. LangChain Core (LCEL) - 基础基石

在构建复杂的 Agent 之前，我们需要先掌握如何“优雅地”调用 LLM。LangChain 现行的标准是 **LCEL (LangChain Expression Language)**。

### 1.1 核心概念：Runnable 与 Pipe (`|`)
LCEL 的核心思想是将所有组件（Prompt, Model, Parser, Retriever 等）都视为 `Runnable`，并通过管道符 `|` 连接起来，就像 Unix 命令一样。

```python
# 传统写法 (伪代码)
prompt = create_prompt(input)
response = llm.predict(prompt)
result = parser.parse(response)

# LCEL 写法
chain = prompt | llm | parser
result = chain.invoke(input)
```

### 1.2 并行执行 (RunnableParallel)
LCEL 允许我们轻松地并行执行多个任务。例如，在规划行程时，我们可以**同时**查询天气和搜索景点，而不是按顺序等待。

```python
# 实战项目 5 中的应用
info_gather_chain = RunnableParallel({
    "weather": get_weather,       # 任务 A
    "attractions": get_attractions # 任务 B (与 A 并行)
})
```

### 👉 实战项目 5: 智能旅行行程规划师
我们将在 **Project 5** 中通过构建一个旅行规划师来深入实践 LCEL，特别是并行执行和结构化输出。

---

## 2. LangGraph - 复杂逻辑编排

当我们掌握了 LCEL 后，会发现它非常适合处理**DAG (有向无环图)**，即单向流程。但是，真正的 Agent 往往需要**循环 (Loops)** 和 **记忆 (Memory)**。

*   *例子*：写代码 -> 运行报错 -> 修改代码 -> 再运行... (这是一个循环)

这时候就需要 **LangGraph**。

### 2.1 核心概念：图 (Graph)
LangGraph 将 Agent 的流程建模为一个图：
*   **Node (节点)**：执行具体工作的函数（通常内部包含一个 LCEL 链）。
*   **Edge (边)**：连接节点的路径。
*   **State (状态)**：在节点之间流动的“记忆”。

### 2.2 状态管理 (State)
State 是 LangGraph 的灵魂。它定义了 Agent 在运行过程中需要记住的数据。

```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages] # 聊天记录
    current_plan: str                       # 当前计划
```

### 👉 实战项目 6: AI 研究与写作助手
我们将在 **Project 6** (原 Project 5) 中构建一个能够自我反思、循环修改的研究员 Agent，深入理解 LangGraph 的状态流转。

---

## 3. 总结：LangChain vs LangGraph

| 特性 | LangChain (LCEL) | LangGraph |
| :--- | :--- | :--- |
| **擅长场景** | 单向工作流 (DAG)、简单链 | 循环工作流 (Cyclic)、多步决策 |
| **核心思想** | 管道 (Pipeline) | 状态机 (State Machine) |
| **记忆机制** | 较弱 (通常靠外部 Memory 组件) | 强 (State 是第一公民) |
| **关系** | **基础** (作为 Graph 中的 Node) | **编排** (组织多个 Node) |

在接下来的学习中，我们将先攻克 LCEL (Project 5)，然后进阶到 LangGraph (Project 6)。
