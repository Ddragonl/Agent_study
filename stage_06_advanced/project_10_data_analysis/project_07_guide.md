# 项目 7: 基于 MCP 架构的智能数据分析 Agent (Smart Data Analyst with MCP)

## 1. 项目简介
这是一个采用 **Model Context Protocol (MCP)** 架构构建的智能 Agent。它展示了如何将工具能力封装为标准化的 MCP Server，并通过 MCP Client 进行调用，实现更灵活、解耦的 Agent 系统。

**核心变革**:
与传统的直接函数调用不同，本项目将“数据爬取”和“数据分析”能力剥离为独立的 **MCP Server** 进程。Agent (作为 Client) 通过标准协议与 Server 通信，这使得工具可以轻松跨语言、跨网络部署，甚至被其他支持 MCP 的 IDE（如 Cursor, VS Code, Trae）直接使用。

## 2. 核心功能
1.  **MCP 架构实践**: 实现了完整的 MCP Server 和 MCP Client 通信流程。
2.  **智能爬虫 (MCP Tool)**: 封装了 GitHub Trending 爬取能力。
3.  **代码解释器 (MCP Tool)**: 封装了 Python 代码执行环境，支持 Pandas/Matplotlib 分析。
4.  **自动可视化**: Agent 编写代码生成图表，并自动保存到 `output/` 目录。

## 3. 目录结构
```
project_07_data_analysis/
├── output/              # 存放生成的图表
├── tools/               # 工具实现逻辑 (业务核心)
│   ├── crawler.py       # 网页爬取逻辑
│   └── analysis.py      # 代码执行逻辑
├── server.py            # [NEW] MCP Server 入口 (定义工具接口)
├── main.py              # [NEW] MCP Client / Agent 入口 (LangGraph 编排)
├── requirements.txt     # 依赖项 (新增 mcp)
└── project_07_guide.md  # 本指南
```

## 4. 关键技术点
*   **Model Context Protocol (MCP)**:
    *   **Server**: 使用 `mcp` 库构建服务，通过 `@mcp.tool()` 暴露功能。
    *   **Client**: 使用 `mcp.client.stdio` 通过标准输入输出连接 Server。
    *   **Protocol**: 学习如何定义资源 (Resources)、提示 (Prompts) 和工具 (Tools)。
*   **LangGraph Integration**: 将异步的 MCP 工具调用适配为 LangGraph 可用的同步/异步工具节点。
*   **Stdio Transport**: 演示了最基础的进程间通信方式（父子进程），易于调试和本地运行。

## 5. 运行方式

### 方式一：运行完整的 Agent (Client + Server)
这是本项目的主要运行方式，Agent 会自动启动 Server 并进行对话。
```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行 Agent
python main.py
```

### 方式二：将 Server 集成到 IDE (如 Trae, Cursor)
你可以将 `server.py` 配置为 IDE 的 MCP Server，让 AI 助手直接拥有数据分析能力！

**配置步骤**:
1.  打开 IDE 的 MCP Server 配置界面。
2.  添加新的 Server:
    *   **Name**: DataAnalysis
    *   **Command**: `python` (请使用虚拟环境的 python 全路径)
    *   **Args**: `absolute/path/to/project_07_data_analysis/server.py`
3.  重启 IDE。现在你可以直接在聊天框问："帮我分析 GitHub Trending Python 项目"，IDE 会直接调用你的代码！

## 6. 扩展思考
*   **远程部署**: 目前使用 Stdio (本地进程) 通信。如何将其改为 SSE (Server-Sent Events) 以支持远程 HTTP 调用？
*   **权限控制**: MCP 协议如何处理敏感操作（如文件写入）的授权？
*   **多 Server 协同**: 一个 Agent 如何同时连接 "GitHub Server", "Database Server", "Browser Server"？
