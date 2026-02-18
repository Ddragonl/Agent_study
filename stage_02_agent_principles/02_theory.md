# 阶段二：Agent 核心原理拆解

## 📖 理论核心

本阶段我们将**脱离任何现成的 Agent 框架** (如 LangChain, AutoGen)，仅使用 Python 和 LLM API，亲手构建一个最小化的 ReAct Agent。
只有理解了底层的 "Prompt Loop" 和 "Function Execution"，你才能真正掌握 Agent 的设计精髓。

### 1. 什么是 Agent?
简而言之，**Agent = LLM + Memory + Planning + Tools**。
如果说 LLM 是大脑，那么 Agent 就是给大脑装上了：
*   **双手 (Tools)**: 联网搜索、读写文件、执行代码。
*   **记忆 (Memory)**: 记住之前的交互和结果。
*   **规划 (Planning)**: 拆解复杂任务，一步步执行。

### 2. ReAct 模式 (Reasoning + Acting)
ReAct (Yao et al., 2022) 是最经典的 Agent 思考模式。它要求模型在执行动作前，先输出一段"思考"。
核心循环如下：
1.  **Thought (思考)**: 我现在应该做什么？
2.  **Action (行动)**: 选择哪个工具？参数是什么？
3.  **Observation (观察)**: 工具返回了什么结果？
4.  **...循环...**
5.  **Final Answer (最终答案)**: 根据观察结果，回答用户问题。

### 3. Tool Use (工具调用) 原理
模型通过输出特定的**文本格式**来调用工具。
例如，我们约定：如果模型输出 `Action: search` 和 `Action Input: 苹果股价`，程序就拦截这段文本，去调用搜索函数，并将结果拼接到 Prompt 中，再次喂给模型。

---

## 💻 实战项目详解

### 项目 3: 手写 Mini-ReAct Agent

#### 📂 项目路径
`stage_02_agent_principles/project_03_mini_react/`

#### 🎯 项目目标
不使用 LangChain，从零实现一个能查询模拟天气和计算数学题的 Agent。
体验 "Prompt 驱动程序逻辑" 的神奇之处。

#### 🛠️ 核心代码解析

**1. ReAct Prompt 模板**
这是 Agent 的灵魂。我们需要告诉模型："你有这些工具，请按照 思考 -> 行动 -> 观察 的格式工作"。

```python
REACT_PROMPT = """
请尽你所能回答以下问题。你可以使用以下工具：

{tool_descs}

请使用以下格式：

问题: 你需要回答的输入问题
思考: 你应该总是思考接下来该做什么
行动: 你采取的行动，必须是 [{tool_names}] 之一
行动输入: 行动的输入参数
观察: 行动的结果
... (这个 思考/行动/行动输入/观察 的循环可以重复 N 次)
思考: 我现在知道最终答案了
最终答案: 针对原始问题的最终答案

开始！

问题: {query}
"""
```

**2. Agent 主循环 (The Loop)**
我们需要编写一个 `while` 循环，不断地：
1.  拼接当前对话历史 (Prompt)。
2.  调用 LLM 获取回复。
3.  **正则匹配** LLM 的回复，寻找 `行动:` 和 `行动输入:`。
4.  如果找到了 Action -> **执行 Python 函数** -> 获取结果 (观察)。
5.  将 Observation (观察) 追加到 Prompt 后面。
6.  如果没有 Action (即找到了 最终答案) -> 结束循环，返回结果。

#### 🚀 如何运行
1.  进入项目目录。
2.  运行主程序：
    ```bash
    .venv\Scripts\python stage_02_agent_principles/project_03_mini_react/main.py
    ```
3.  尝试提问：
    *   "查询北京的天气，然后计算 100 乘以 2 再加上天气的温度是多少？"
