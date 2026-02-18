import os
import sys
from textwrap import dedent
from dotenv import load_dotenv

# 添加项目根目录到 sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool

# 加载环境变量
load_dotenv()

# ==========================================
# 1. 定义自定义工具 (Custom Tools)
# ==========================================

@tool("Tavily Search")
def search_tool(query: str):
    """
    Useful to search the internet for the latest news and information.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Error: TAVILY_API_KEY not found in environment variables. Using mock data."
    
    try:
        from tavily import TavilyClient
        client = TavilyClient(api_key=api_key)
        response = client.search(query=query, search_depth="basic", max_results=5)
        return response['results']
    except ImportError:
        return "Error: tavily-python library not installed."
    except Exception as e:
        return f"Error during search: {e}"

# 模拟搜索工具 (当没有 API Key 时使用)
@tool("Mock Search")
def mock_search_tool(query: str):
    """
    Simulates a search engine for testing purposes.
    """
    return [
        {"title": "OpenAI 发布 GPT-5 预览版", "content": "OpenAI 刚刚发布了 GPT-5 的预览版，具备更强的推理能力..."},
        {"title": "Google DeepMind 新突破", "content": "DeepMind 在生物学领域取得重大突破，AlphaFold 3 发布..."},
        {"title": "Meta 开源 Llama 4", "content": "Meta 宣布开源 Llama 4 模型，参数量达到 400B..."},
        {"title": "Apple 集成生成式 AI", "content": "Apple 在最新的 iOS 更新中深度集成了生成式 AI 功能..."},
        {"title": "AI 监管法案通过", "content": "欧盟正式通过了全面的 AI 监管法案..."}
    ]

# 根据环境选择工具
current_tools = [search_tool] if os.getenv("TAVILY_API_KEY") else [mock_search_tool]
print(f"🔧 使用工具: {'Tavily Search' if os.getenv('TAVILY_API_KEY') else 'Mock Search'}")

# ==========================================
# 2. 初始化 LLM
# ==========================================

# 使用 CrewAI 的 LLM 类配置 DeepSeek
llm = LLM(
    model="openai/deepseek-chat",
    temperature=0.7,
    base_url="https://api.deepseek.com",
    api_key=os.getenv("DEEPSEEK_API_KEY")
)

# ==========================================
# 3. 定义 Agents (角色)
# ==========================================

# 角色 1: 科技资讯研究员
researcher = Agent(
    role='高级科技资讯研究员',
    goal='揭示人工智能和科技领域的最新前沿动态',
    backstory=dedent("""
        你是一名拥有10年经验的资深科技分析师。
        你擅长从海量信息中挖掘出最具价值的新闻线索。
        你对 AI、机器学习、大模型等领域有深刻的理解。
    """),
    tools=current_tools,
    llm=llm,
    verbose=True,
    allow_delegation=False
)

# 角色 2: 科技博客作家
writer = Agent(
    role='科技博客作家',
    goal='撰写引人入胜、通俗易懂的科技博客文章',
    backstory=dedent("""
        你是一名才华横溢的科技作家，擅长将复杂的技术概念转化为通俗易懂的故事。
        你的文章风格幽默风趣，深受读者喜爱。
        你总是能从研究员提供的素材中提炼出独特的观点。
    """),
    llm=llm,
    verbose=True,
    allow_delegation=False
)

# 角色 3: 主编
editor = Agent(
    role='主编',
    goal='确保内容质量，把控文章风格和格式',
    backstory=dedent("""
        你是一名严谨的主编，对文字有着近乎偏执的要求。
        你负责审核作家的文章，确保没有事实错误，逻辑通顺，且格式完美。
        你会将文章整理成最终的 Newsletter 格式。
    """),
    llm=llm,
    verbose=True,
    allow_delegation=False
)

# ==========================================
# 4. 定义 Tasks (任务)
# ==========================================

# 任务 1: 搜索资讯
research_task = Task(
    description=dedent("""
        请搜索最近一周关于 "Artificial Intelligence" 和 "LLM" 的最新重要新闻。
        找出至少 3 条最具影响力的发布或突破。
        整理出每条新闻的标题、来源和核心摘要。
    """),
    expected_output="一份包含 3-5 条最新 AI 关键新闻的详细简报。",
    agent=researcher
)

# 任务 2: 撰写草稿
write_task = Task(
    description=dedent("""
        根据研究员提供的简报，撰写一篇科技周报的博客文章。
        文章应该包含一个吸引人的标题，以及对每条新闻的深度解读。
        请用中文撰写，风格要专业且生动。
    """),
    expected_output="一篇结构完整的科技周报博客文章草稿（Markdown 格式）。",
    agent=writer
)

# 任务 3: 编辑定稿
edit_task = Task(
    description=dedent("""
        作为主编，请审阅作家的草稿。
        1. 检查是否有逻辑漏洞或事实错误。
        2. 优化语言表达，使其更流畅。
        3. 确保格式为标准的 Markdown，包含一级标题、二级标题和列表。
        4. 在文章末尾添加一段简短的“编辑点评”。
    """),
    expected_output="最终定稿的科技周报（Markdown 格式）。",
    agent=editor
)

# ==========================================
# 5. 定义 Crew (团队) 并执行
# ==========================================

newsletter_crew = Crew(
    agents=[researcher, writer, editor],
    tasks=[research_task, write_task, edit_task],
    process=Process.sequential,  # 顺序执行：研究 -> 写作 -> 编辑
    verbose=True
)

if __name__ == "__main__":
    print("🚀 全自动科技资讯周报团队 (CrewAI) 启动中...")
    print("---------------------------------------")
    
    result = newsletter_crew.kickoff()
    
    print("\n\n########################")
    print("## 最终产出 (Final Output) ##")
    print("########################\n")
    print(result)
