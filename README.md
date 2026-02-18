# AI Agent 开发实战教程 (从 0 到 1)

这是一个专为 Python 开发者打造的 AI Agent 系统性学习仓库。通过 7 个阶段的循序渐进，结合 10+ 个实战项目，帮助你掌握从 LLM 基础调用到构建企业级 Multi-Agent 系统的核心技能。

## 🎯 教程定位
*   **适用人群**：具备 Python 基础，希望转行或进阶 AI Agent 开发的工程师。
*   **核心理念**：循序渐进，理论服务于实战。
*   **技术栈**：OpenAI/DeepSeek API, LangChain, LangGraph, RAG (ChromaDB), Multi-Agent (AutoGen/CrewAI/AgentScope), MCP.

## 📂 教程目录

本教程分为 7 个阶段，每个阶段都包含理论讲解和实战代码：

*   **[阶段一：大模型交互与结构化输出](stage_01_llm_basics)**
    *   项目 1: 命令行智能聊天机器人
    *   项目 2: 智能简历结构化提取工具
*   **[阶段二：Agent 核心原理拆解](stage_02_agent_principles)**
    *   项目 3: 手写 Mini-ReAct Agent (不依赖框架)
*   **[阶段三：RAG 与 记忆增强](stage_03_rag_and_memory)**
    *   项目 4: 数学建模知识库助手 (基于 PDF 的 RAG)
*   **[阶段四：企业级开发框架 LangChain & LangGraph](stage_04_enterprise_frameworks)**
    *   项目 5: 智能旅行行程规划师 (LangChain LCEL)
    *   项目 6: AI 智能写作与反思助手 (LangGraph)
*   **[阶段五：多智能体协作 (Multi-Agent)](stage_05_multi_agent)**
    *   项目 7: 虚拟软件开发公司 (Microsoft AutoGen)
    *   项目 8: 全自动科技资讯周报团队 (CrewAI)
    *   项目 9: AI 狼人杀竞技场 (阿里 AgentScope)
*   **[阶段六：前沿协议与技能扩展](stage_06_advanced)**
    *   项目 10: 智能数据爬取与分析 Agent (MCP 协议)
*   **[阶段七：面试题库](stage_07_interview_prep)**
    *   [AI Agent 开发工程师面试题库 (附参考答案)](stage_07_interview_prep/07_interview_questions.md)

## 📖 使用说明

关于每个阶段的详细理论介绍、环境配置以及代码运行方式，请务必阅读：
👉 **[详细使用说明与课程大纲](使用说明.md)**

## 🚀 快速开始

1.  克隆仓库
    ```bash
    git clone https://gitee.com/your-username/agent-study.git
    cd agent-study
    ```

2.  创建虚拟环境
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # Windows: .venv\Scripts\activate
    ```

3.  安装依赖
    ```bash
    pip install -r requirements.txt
    ```

4.  配置环境变量
    复制 `.env.example` 为 `.env`，并填入你的 API Key。

5.  运行项目
    进入对应阶段的目录，查看 `README.md` 或 `guide.md` 运行代码。
