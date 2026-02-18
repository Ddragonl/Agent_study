# Project 8: 全自动科技资讯周报团队 (CrewAI)

## 🎯 项目目标
本项目的核心目标是掌握 **CrewAI** 框架，通过构建一个多 Agent 协作的“虚拟编辑部”，体验角色扮演与流程编排的强大能力。
我们将模拟一个科技媒体团队：
1.  **高级研究员 (Researcher)**: 负责全网搜索最新的 AI 资讯。
2.  **资深作家 (Writer)**: 将枯燥的新闻转化为生动的博客文章。
3.  **主编 (Editor)**: 审核文章质量，确保逻辑通顺、格式完美。

## 🛠️ 技术栈
*   **CrewAI**: 专注于角色（Role-Playing）和流程（Process）的多 Agent 框架。
*   **Agent**: 定义拥有特定角色、目标和背景故事的智能体。
*   **Task**: 定义具体的任务描述和预期输出。
*   **Process**: 定义任务执行顺序（如：顺序执行 Sequential, 层级执行 Hierarchical）。
*   **Tools**: 集成外部工具（如 Tavily Search）。

## 📂 文件结构
```
project_08_newsletter_crew/
├── main.py              # 主程序入口 (定义 Agents, Tasks, Crew)
└── project_08_guide.md  # 本文档
```

## 🚀 如何运行

### 1. 安装依赖
确保已安装 `crewai` 和 `crewai-tools`：
```bash
pip install crewai crewai-tools tavily-python
```

### 2. 配置 API Key
本项目依赖以下环境变量（请在 `.env` 文件中配置）：
*   `DEEPSEEK_API_KEY`: 用于驱动所有 Agent 的大脑。
*   `TAVILY_API_KEY` (可选): 用于真实联网搜索。如果没有配置，将自动使用模拟数据。

### 3. 运行程序
在终端中运行：
```bash
python stage_05_multi_agent/project_08_newsletter_crew/main.py
```

## 🧠 核心代码解析 (CrewAI)

### 1. 定义角色 (Agent)
CrewAI 的一大特色是强调 **角色扮演 (Role-Playing)**。通过设定 `role`, `goal`, `backstory`，让 Agent 更加专注和拟人化。
```python
researcher = Agent(
    role='高级科技资讯研究员',
    goal='揭示人工智能和科技领域的最新前沿动态',
    backstory="你是一名拥有10年经验的资深科技分析师...",
    tools=[search_tool], # 赋予搜索工具
    allow_delegation=False # 是否允许将任务委派给其他 Agent
)
```

### 2. 定义任务 (Task)
任务描述越清晰，Agent 的执行效果越好。
```python
research_task = Task(
    description="搜索最近一周关于 AI 的最新重要新闻...",
    expected_output="一份包含 3-5 条最新 AI 关键新闻的详细简报。",
    agent=researcher # 指定由谁负责
)
```

### 3. 组建团队 (Crew)
将 Agents 和 Tasks 组合在一起，设定执行流程。
```python
newsletter_crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[research_task, write_task, edit_task],
    process=Process.sequential,  # 顺序执行：Task 1 -> Task 2 -> Task 3
    verbose=True
)
```

### 4. 启动 (Kickoff)
```python
result = newsletter_crew.kickoff()
```

## 🌟 运行效果预期
你会看到控制台输出 Agent 之间的协作过程：
1.  **Researcher** 开始思考，调用搜索工具，获取新闻。
2.  **Researcher** 整理出简报，传递给 **Writer**。
3.  **Writer** 根据简报撰写初稿，风格生动有趣。
4.  **Editor** 接手初稿，进行润色和格式调整，最终输出一篇完美的科技周报。
