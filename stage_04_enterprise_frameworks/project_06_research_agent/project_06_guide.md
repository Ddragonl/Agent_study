# 项目 5: AI 智能写作助手 (Research & Writing Agent)

> **项目目标**：构建一个基于 LangGraph 的智能写作 Agent，它不仅能写文章，还能自我反思、修改，直到写出高质量的内容。

## 1. 为什么选择这个项目？
传统的线性 Chain (链) 结构是：`Prompt -> LLM -> Output`。
但在真实写作中，我们通常会：`构思 -> 初稿 -> (自我检查 -> 修改 -> 再次检查) -> 定稿`。
括号里的部分是一个 **循环 (Loop)**，这是 LangGraph 最擅长处理的场景。

这个项目将带你学习：
1.  **State (状态管理)**: 如何在多步操作中保持上下文（比如记住当前的草稿版本）。
2.  **Cyclic Graph (循环图)**: 如何构建“写不好就重写”的逻辑。
3.  **Reflection (反思)**: 让 LLM 扮演“批评家”角色，自己找自己的茬。

## 2. 系统架构
我们将构建一个包含三个核心节点的图：

1.  **Planner (策划)**: 根据用户主题，生成写作大纲。
2.  **Writer (写作)**: 根据大纲撰写或修改文章。
3.  **Critique (批评)**: 检查文章质量，提出修改意见。

**流程图**:
```mermaid
graph TD
    Start --> Planner
    Planner --> Writer
    Writer --> Critique
    Critique --> Decision{是否满意?}
    Decision -- 是 --> End
    Decision -- 否 --> Writer
```

## 3. 快速开始

### 3.1 安装依赖
确保你已经安装了 `requirements.txt` 中的新依赖：
```bash
pip install -r requirements.txt
```

### 3.2 运行项目
```bash
python stage_04_langgraph/project_05_research_agent/main.py
```

## 4. 核心代码解析

### 4.1 定义状态 (State)
我们需要在各个节点之间传递什么数据？
- `topic`: 用户的主题
- `outline`: 大纲
- `draft`: 草稿
- `critique`: 批评意见
- `revision_count`: 修改次数 (防止死循环)

### 4.2 定义节点 (Nodes)
- `plan_node`: 调用 LLM 生成大纲。
- `write_node`: 调用 LLM 写初稿，或者根据批评意见修改草稿。
- `critique_node`: 调用 LLM 提出修改建议。

### 4.3 定义边 (Edges)
- `should_continue`: 这是一个条件边。它会检查 `critique` 的结果。如果评价通过，或者修改次数达到上限，就结束；否则回到 `write_node`。

## 5. 进阶思考
- 如何加入 **Human-in-the-loop**？在 `Critique` 之后暂停，让用户人工审核，如果用户不满意再修改。
- 如何加入 **Web Search**？在 `Planner` 之前增加一个 `Research` 节点，先搜索资料，再写大纲。
