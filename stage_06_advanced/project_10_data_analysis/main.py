import os
import sys
import asyncio
from typing import TypedDict, Annotated, List
from dotenv import load_dotenv

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import StructuredTool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

# MCP Imports
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Load environment variables
load_dotenv()

# ==========================================
# 1. MCP Client Configuration
# ==========================================

# 定义 MCP Server 参数
server_params = StdioServerParameters(
    command="python",
    args=[os.path.join(os.path.dirname(__file__), "server.py")],
    env=os.environ.copy() # 传递环境变量
)

async def create_mcp_tools():
    """
    连接到 MCP Server 并将工具转换为 LangChain 工具。
    注意：这是一个异步过程，我们需要在运行图之前完成它。
    由于 LangGraph 构建是静态的，我们在这里做一个特殊的处理：
    我们将创建一个 Context Manager 来管理 MCP 连接，
    但在本次演示中，为了简化与 LangGraph 的集成，我们将每次调用工具时动态连接
    或者（更好的方式）在主流程中建立连接并保持会话。
    
    为了演示简单性，我们将定义 LangChain 工具，其内部实现会调用 MCP Server。
    但在实际生产中，应保持长连接。
    
    这里我们采用 "On-demand Connection" 模式（简单但效率较低），
    或者 "Global Session" 模式（需要全局变量）。
    """
    
    # 我们使用一个简单的全局会话管理策略
    # 在本脚本运行期间保持连接
    pass

# 由于 LangChain 的工具是同步调用的（通常），而 MCP Client 是异步的
# 我们需要一个适配器。
# 这里我们定义两个特定的工具，它们内部会启动临时的 MCP 会话来调用 Server。
# (注意：这在生产环境中效率不高，但能清晰展示 Client -> Server 的调用关系)

async def _call_mcp_tool(tool_name: str, arguments: dict):
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments=arguments)
            # result.content 是一个 TextContent 或 ImageContent 的列表
            # 我们提取文本内容
            text_content = []
            for content in result.content:
                if content.type == "text":
                    text_content.append(content.text)
            return "\n".join(text_content)

# 包装为同步函数供 LangChain 使用 (使用 asyncio.run)
def call_get_github_trending(language: str = "python"):
    return asyncio.run(_call_mcp_tool("get_github_trending", {"language": language}))

def call_analyze_data(code: str):
    return asyncio.run(_call_mcp_tool("analyze_data", {"code": code}))

# 定义 LangChain 工具
get_github_trending_tool = StructuredTool.from_function(
    func=call_get_github_trending,
    name="get_github_trending",
    description="获取 GitHub 上特定语言的当前热门仓库。返回包含名称、星数和描述的数据。"
)

analyze_data_tool = StructuredTool.from_function(
    func=call_analyze_data,
    name="analyze_data",
    description="执行 Python 代码以分析数据或生成图表。输入代码必须定义数据并调用 save_plot(filename) 保存图表。"
)

tools = [get_github_trending_tool, analyze_data_tool]

# ==========================================
# 2. 定义状态 (Define State)
# ==========================================

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

# ==========================================
# 3. 定义节点 (Define Nodes)
# ==========================================

# 初始化 LLM
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0,
    openai_api_base="https://api.deepseek.com",
    openai_api_key=os.getenv("DEEPSEEK_API_KEY")
)

# 绑定工具到 LLM
llm_with_tools = llm.bind_tools(tools)

def agent_node(state: AgentState):
    """
    Agent 的大脑。决定下一步做什么。
    """
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

def should_continue(state: AgentState):
    """
    决定是停止还是调用工具。
    """
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "tools"
    return END

# ==========================================
# 4. 构建图 (Build Graph)
# ==========================================

workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))

# 添加边
workflow.set_entry_point("agent")
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools",
        END: END
    }
)
workflow.add_edge("tools", "agent")

# 编译
app = workflow.compile()

# ==========================================
# 5. 主执行 (Main Execution)
# ==========================================

if __name__ == "__main__":
    print("🚀 启动 MCP 架构数据分析 Agent...")
    print(f"🔗 连接到 MCP Server: {server_params.command} {server_params.args}")
    
    # 用户输入
    user_input = "请帮我分析一下 GitHub 上 Python 的热门项目，画一个柱状图展示 Star 数最高的 5 个项目，并保存图表。"
    print(f"用户: {user_input}")
    
    # 运行图
    inputs = {"messages": [HumanMessage(content=user_input)]}
    
    # 增加 recursion_limit
    for chunk in app.stream(inputs, config={"recursion_limit": 50}):
        for key, value in chunk.items():
            print(f"\n---- 节点: {key} ----")
            # print(value)
            
    print("\n✅ 任务完成。请检查 'stage_06_advanced/project_07_data_analysis/output' 目录查看结果。")
