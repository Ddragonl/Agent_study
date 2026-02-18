import os
import sys

# Add project root to sys.path to allow importing tools
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from mcp.server.fastmcp import FastMCP
from stage_06_advanced.project_10_data_analysis.tools.crawler import crawl_github_trending
from stage_06_advanced.project_10_data_analysis.tools.analysis import execute_analysis_code

# 初始化 MCP Server
mcp = FastMCP("DataAnalysisServer")

@mcp.tool()
def get_github_trending(language: str = "python") -> str:
    """
    获取 GitHub 上特定语言的当前热门仓库。
    返回包含 'name'（名称）、'stars'（星数）和 'description'（描述）的字典列表的字符串表示。
    """
    results = crawl_github_trending(language)
    return str(results)

@mcp.tool()
def analyze_data(code: str) -> str:
    """
    执行 Python 代码以分析数据或生成图表。
    你可以使用 'pd' (pandas), 'plt' (matplotlib.pyplot), 'sns' (seaborn)。
    重要提示:
    1. 如果你要展示图表，请在最后调用 `save_plot(filename)`。切勿调用 plt.show()。
    2. 输入数据必须在代码中定义（例如，从你获取的原始数据创建一个 DataFrame）。
    3. 如果用户用中文提问，请在图表标题和标签中使用中文。
    """
    return execute_analysis_code(code)

if __name__ == "__main__":
    # 以 stdio 模式运行服务器
    mcp.run()
