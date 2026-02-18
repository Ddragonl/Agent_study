# Project 5: 智能旅行行程规划师 (Smart Travel Planner)

## 🎯 项目目标
本项目的核心目标是掌握 **LangChain Core (LCEL)** 的声明式编程范式，并学习如何集成真实世界的 API。
我们将构建一个智能旅行规划师，它能够：
1.  **并行获取信息**: 同时查询实时天气 (OpenWeatherMap) 和热门景点 (Tavily Search)。
2.  **链式处理**: 将获取的信息传递给 LLM 进行推理。
3.  **结构化输出**: 强制 LLM 输出符合 Pydantic 定义的 JSON 格式行程单。

## 🛠️ 技术栈
*   **LangChain Core**: `RunnableParallel`, `RunnableSequence` (`|` 操作符)。
*   **Structured Output**: `PydanticOutputParser` (确保输出格式稳定)。
*   **Pydantic**: 定义严格的数据模型。
*   **外部 API**:
    *   **OpenWeatherMap**: 获取实时天气数据。
    *   **Tavily Search**: 专为 LLM 设计的搜索引擎，用于获取景点信息。

## 📂 文件结构
```
project_05_travel_planner/
├── main.py              # 主程序入口 (包含 API 调用和 LCEL 链定义)
└── project_05_guide.md  # 本文档
```

## 🔑 API Key 获取指南
为了体验真实数据的强大，建议申请以下免费 API Key：

### 1. OpenWeatherMap (天气)
*   **官网**: [openweathermap.org](https://openweathermap.org/)
*   **步骤**: 注册账号 -> API Keys -> Create Key。
*   **配置**: 将 Key 添加到 `.env` 文件中：`OPENWEATHERMAP_API_KEY=你的Key`。

### 2. Tavily Search (搜索)
*   **官网**: [tavily.com](https://tavily.com/)
*   **步骤**: 注册账号 -> 获取 API Key (每月有免费额度)。
*   **配置**: 将 Key 添加到 `.env` 文件中：`TAVILY_API_KEY=你的Key`。

> **提示**: 如果没有配置 API Key，程序会自动降级使用模拟数据运行，不会报错。

## 🚀 如何运行
1.  安装依赖：
    ```bash
    pip install pyowm tavily-python
    ```
2.  确保已配置 `.env` 文件中的 `DEEPSEEK_API_KEY` 以及可选的 API Keys。
3.  在终端中运行：
    ```bash
    python stage_04_enterprise_frameworks/project_05_travel_planner/main.py
    ```

## 🧠 核心代码解析 (LCEL)
```python
# 1. 并行执行 (RunnableParallel)
# 这里同时启动了两个任务：查天气 和 搜景点
info_gather_chain = RunnableParallel({
    "destination": lambda x: x["destination"],
    "duration": lambda x: x["duration"],
    "weather": lambda x: get_weather(x["destination"]),       # 自动调用函数
    "attractions": lambda x: ", ".join(get_attractions(x["destination"])),
    "format_instructions": lambda x: parser.get_format_instructions()
})

# 2. 链式调用 (Pipe |)
# 数据流向：信息收集 -> Prompt 组装 -> LLM 推理 -> 格式解析
planner_chain = (
    info_gather_chain 
    | planner_prompt 
    | llm
    | parser
)
```
这段代码展示了 LCEL 的优雅之处：数据像流水线一样经过各个处理环节，逻辑清晰且易于扩展。
