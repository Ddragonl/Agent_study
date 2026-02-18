# 阶段五：多智能体协作 (Multi-Agent)

> **阶段目标**：一个 Agent 搞不定怎么办？组建 Agent 团队。本阶段我们将深入学习 **Multi-Agent Systems (MAS)**，通过三个不同风格的框架（AutoGen, CrewAI, AgentScope），掌握如何设计 SOP (标准作业程序)，让多个 Agent 各司其职，协同完成复杂任务。

---

## 1. 为什么需要多智能体 (Multi-Agent)？

在前面的阶段，我们主要关注 **Single Agent** (单体智能体)。虽然它能通过 Tool Use 和 RAG 解决很多问题，但面临更复杂的场景时，它有明显的局限性：

1.  **Context Window 限制**: 如果让一个 Agent 既写代码，又写测试，还写文档，Context 会变得非常长，导致“遗忘”或“幻觉”。
2.  **角色混乱**: 要求同一个 Prompt 既像“架构师”一样宏观思考，又像“QA”一样挑剔细节，很难兼顾。
3.  **缺乏制衡**: 没有人 Review 它的代码，容易产生 Bug。

**Multi-Agent Systems (MAS)** 模仿了人类公司的运作方式：**分工协作**。

*   **分工**: 每个 Agent 只负责一小块任务 (如：只写 Python 代码)。
*   **协作**: Agent 之间通过对话来交换信息。

---

## 2. 核心协作模式

### 2.1 Sequential (顺序流水线)
像工厂流水线一样，A 做完交给 B，B 做完交给 C。
*   **场景**: 写新闻稿 (收集素材 -> 撰写 -> 翻译 -> 发布)。
*   **代表框架**: **CrewAI** (Project 8)。

### 2.2 Hierarchical (层级式)
类似于公司组织架构。
*   **Manager (经理)**: 负责拆解任务，分派给下属。
*   **Worker (员工)**: 执行具体任务，向经理汇报。
*   **场景**: 开发一个游戏 (经理分派给 美术、策划、程序)。

### 2.3 Joint Chat (群聊 / 联合会话)
所有 Agent 在一个聊天室里畅所欲言，或者按照一定的规则轮流发言。
*   **场景**: 头脑风暴，多方辩论，游戏仿真。
*   **代表框架**: **AutoGen** (Project 7), **AgentScope** (Project 9)。

---

## 3. 三大主流框架实战

我们将通过三个项目，分别体验三种不同的 MAS 设计哲学。

### 3.1 Microsoft AutoGen (Project 7: 虚拟软件公司)
微软推出的框架，核心概念是 **ConversableAgent** (可对话智能体)。
*   **核心特性**: **Code Execution** (代码执行)。Agent 不仅能写代码，还能在本地/Docker 环境中运行代码，并根据报错信息自动修复 Bug。
*   **实战**: 构建一个包含产品经理、工程师、用户代理的软件公司，自动编写贪吃蛇游戏。

### 3.2 CrewAI (Project 8: 全自动资讯周报团队)
基于 LangChain 构建，更强调 **Role-Playing** (角色扮演) 和 **Process** (流程编排)。
*   **核心特性**: 结构清晰 (Agent -> Task -> Process)。非常适合任务明确、流程固定的工作流。
*   **实战**: 组建一个由研究员、作家、主编组成的编辑部，自动搜集 AI 资讯并撰写高质量周报。

### 3.3 AgentScope (Project 9: 狼人杀竞技场)
阿里巴巴推出的框架，强调 **Simulation** (仿真) 和 **Distribution** (分布式)。
*   **核心特性**: 提供了丰富的预置 Agent 和交互模式，特别适合大规模社会模拟和游戏博弈。
*   **实战**: 构建一个 6 人局的狼人杀游戏，观察 AI 如何伪装、推理、投票和博弈。

---

## 4. 总结：如何选择框架？

| 框架 | 擅长领域 | 关键词 |
| :--- | :--- | :--- |
| **AutoGen** | 编码任务、复杂对话、需要代码执行 | Code Execution, Conversation |
| **CrewAI** | 内容创作、固定流程的任务、角色扮演 | Role-Playing, Process, Tasks |
| **AgentScope** | 游戏仿真、大规模模拟、容错性 | Simulation, Game, Distribution |
