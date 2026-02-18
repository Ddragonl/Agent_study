# 项目 3: 手写 Mini-ReAct Agent

## 🎯 项目目标
不使用任何 Agent 框架 (如 LangChain)，仅用 Python 原生代码和 OpenAI 接口，实现一个具备 **推理 (Reasoning)** 和 **行动 (Acting)** 能力的 Agent。

## 🛠️ 核心机制
本项目实现了经典的 **ReAct Loop**:
1.  **Prompt 构造**: 告诉 LLM 可用的工具和输出格式 (Thought/Action/Action Input)。
2.  **Stop Sequence**: 调用 API 时设置 `stop=["Observation:"]`，让模型在想要获取外部信息时停下来。
3.  **正则解析**: 解析模型输出的 `Action` 和 `Action Input`。
4.  **工具执行**: 运行对应的 Python 函数。
5.  **递归/循环**: 将工具运行结果 (Observation) 喂回给模型，让它继续思考。

## 🚀 如何运行
1.  确保 `.env` 文件中配置了 `DEEPSEEK_API_KEY`。
2.  在项目根目录运行：
    ```bash
    .venv\Scripts\python stage_02_agent_principles/project_03_mini_react/main.py
    ```
3.  测试 Case:
    *   `15 * 15 + 400 等于多少?` (测试 calculate 工具)
    *   `查询北京的天气` (测试 get_weather 工具)
    *   `查询北京的天气，并将温度数值乘以 10` (测试多步推理: 搜索 -> 提取 -> 计算)

## ⚠️ 注意事项
*   本项目中的 `calculate` 工具使用了 `eval()` 函数，仅用于教学演示，**切勿在生产环境中使用**，否则有极大的安全风险 (Prompt Injection)。
*   `get_weather` 是模拟数据，只支持 "Beijing", "Shanghai", "New York" 等少数城市。
