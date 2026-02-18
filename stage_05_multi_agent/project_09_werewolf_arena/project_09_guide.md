# Project 9: AI 狼人杀竞技场 (AgentScope)

## 1. 项目简介
本项目使用 **AgentScope** 框架构建一个 6 人局的 AI 狼人杀竞技场。
AgentScope 是阿里巴巴开源的多智能体框架，特别适合构建大规模、高交互性的游戏和仿真环境。

### 核心亮点
*   **消息中心 (MsgHub)**: 灵活的消息广播机制，支持“公聊”和“私聊”。
*   **流水线 (Pipeline)**: 清晰的定义游戏流程（黑夜 -> 白天 -> 投票）。
*   **角色扮演**: 不同的 Agent 拥有不同的身份、视角和胜利条件。

## 2. 游戏规则 (简化版)
*   **玩家配置**: 2 狼人, 2 平民, 1 预言家, 1 女巫。
*   **胜利条件**:
    *   **好人阵营**: 所有狼人出局。
    *   **狼人阵营**: 所有神职（预言家+女巫）或所有平民出局（屠边规则）。
*   **流程**:
    1.  **黑夜**: 狼人杀人，预言家验人，女巫使用药水。
    2.  **白天**: 竞选警长（简化起见跳过），轮流发言。
    3.  **投票**: 所有玩家投票放逐一人。

## 3. 环境配置

本项目依赖 `agentscope`。

```bash
pip install agentscope
```

## 4. 运行方法

确保你已经配置了 `DEEPSEEK_API_KEY` (或其他兼容 OpenAI 格式的 Key)。

```bash
python stage_05_multi_agent/project_09_werewolf_arena/main.py
```

## 5. 核心代码解析

*   **Agent 定义**: 继承 `AgentBase`，实现 `reply` 方法。
*   **MsgHub**: 使用 `with msghub(participants=...):` 来创建讨论组。
*   **Pipeline**: 使用 `SequentialPipeline` 串联各个阶段。

## 6. 进阶思考
*   如何让 AI 学会“悍跳”预言家？
*   如何通过 Prompt 优化 AI 的逻辑推理能力？
*   如何引入“复盘”机制，让 AI 总结整局游戏的得失？
