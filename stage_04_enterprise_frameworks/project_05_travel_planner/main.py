import os
import sys
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# 添加项目根目录到 sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from langchain_core.output_parsers import PydanticOutputParser

# 导入第三方 API 库 (需在 requirements.txt 中添加 pyowm 和 tavily-python)
try:
    from pyowm import OWM
    from tavily import TavilyClient
except ImportError:
    print("⚠️ 警告: 未检测到 pyowm 或 tavily-python 库，请运行 `pip install pyowm tavily-python`")

# 加载环境变量
load_dotenv()

# ==========================================
# 1. 定义数据模型 (结构化输出)
# ==========================================

class Activity(BaseModel):
    time: str = Field(description="活动时间，例如 '上午', '下午', '10:00'")
    description: str = Field(description="活动详细描述")
    location: str = Field(description="活动地点")

class DayPlan(BaseModel):
    day: int = Field(description="第几天 (1, 2, ...)")
    weather_forecast: str = Field(description="当天的天气预报")
    activities: List[Activity] = Field(description="当天的活动列表")

class Itinerary(BaseModel):
    destination: str = Field(description="目的地城市或国家")
    duration: int = Field(description="总天数")
    total_cost_estimate: str = Field(description="预估总花费范围")
    daily_plans: List[DayPlan] = Field(description="每日详细计划")
    packing_tips: List[str] = Field(description="基于天气和活动的打包建议列表")

# ==========================================
# 2. 定义工具函数 (真实 API 调用)
# ==========================================

def get_weather(destination: str) -> str:
    """
    获取天气预报。
    优先使用 OpenWeatherMap API，如果未配置 API Key 则使用模拟数据。
    """
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    
    if api_key:
        try:
            print(f"🌤️ 正在调用 OpenWeatherMap API 查询 {destination} 的天气...")
            owm = OWM(api_key)
            mgr = owm.weather_manager()
            # 简单起见，查询当前天气（真实场景可查询 Forecast）
            observation = mgr.weather_at_place(destination)
            w = observation.weather
            status = w.detailed_status
            temp = w.temperature('celsius')['temp']
            return f"{status}, {temp}°C"
        except Exception as e:
            print(f"❌ OpenWeatherMap 调用失败: {e}，将使用模拟数据。")
    
    # 模拟数据 fallback
    print(f"DEBUG: 使用模拟天气数据 ({destination})...")
    if len(destination) % 2 == 0:
        return "晴朗, 25°C"
    else:
        return "多云转小雨, 18°C"

def get_attractions(destination: str) -> List[str]:
    """
    获取热门景点。
    优先使用 Tavily Search API，如果未配置 API Key 则使用模拟数据。
    """
    api_key = os.getenv("TAVILY_API_KEY")
    
    if api_key:
        try:
            print(f"🔍 正在调用 Tavily API 搜索 {destination} 的景点...")
            tavily = TavilyClient(api_key=api_key)
            # 搜索景点
            response = tavily.search(query=f"top tourist attractions in {destination}", search_depth="basic", max_results=5)
            # 提取标题
            attractions = [result['content'][:50] + "..." for result in response['results']]
            return attractions
        except Exception as e:
            print(f"❌ Tavily 调用失败: {e}，将使用模拟数据。")

    # 模拟数据 fallback
    print(f"DEBUG: 使用模拟景点数据 ({destination})...")
    return [
        f"{destination} 博物馆",
        f"{destination} 中央公园",
        f"{destination} 老街",
        f"{destination} 电视塔",
        "当地美食街"
    ]

# ==========================================
# 3. 定义 LangChain 流程 (LCEL)
# ==========================================

# 初始化 LLM
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0.7,
    openai_api_base="https://api.deepseek.com",
    openai_api_key=os.getenv("DEEPSEEK_API_KEY")
)

# 设置输出解析器
parser = PydanticOutputParser(pydantic_object=Itinerary)

# 1. 信息收集链 (并行执行)
# 使用 RunnableParallel 并行调用天气和景点工具
info_gather_chain = RunnableParallel({
    "destination": lambda x: x["destination"],
    "duration": lambda x: x["duration"],
    "weather": lambda x: get_weather(x["destination"]),
    "attractions": lambda x: ", ".join(get_attractions(x["destination"])),
    "format_instructions": lambda x: parser.get_format_instructions()
})

# 2. 规划生成链
planner_prompt = ChatPromptTemplate.from_template("""
你是一位经验丰富的旅行规划师。请为去 {destination} 的旅行制定一份 {duration} 天的行程。

这里有一些实时信息供参考：
- 天气预报: {weather}
- 热门景点/资讯: {attractions}

请规划一次平衡的旅行，包含观光、美食和放松。
确保活动安排在地理位置上是合理的。
根据天气情况提供打包建议。

{format_instructions}
""")

# 3. 组装总链
planner_chain = (
    info_gather_chain 
    | planner_prompt 
    | llm
    | parser
)

# ==========================================
# 4. 主程序入口
# ==========================================

if __name__ == "__main__":
    print("🚀 智能旅行行程规划师 (LangChain LCEL 版)")
    print("---------------------------------------")
    
    # 检查 API Key 状态
    if not os.getenv("OPENWEATHERMAP_API_KEY"):
        print("💡 提示: 未检测到 OPENWEATHERMAP_API_KEY，将使用模拟天气数据。")
    if not os.getenv("TAVILY_API_KEY"):
        print("💡 提示: 未检测到 TAVILY_API_KEY，将使用模拟景点数据。")
    print("---------------------------------------\n")

    # 用户输入
    user_destination = "Chengdu"
    user_duration = 3
    
    print(f"正在为您规划去 {user_destination} 的 {user_duration} 天行程...\n")
    
    try:
        # 调用链
        result = planner_chain.invoke({
            "destination": user_destination,
            "duration": user_duration
        })
        
        # 展示结果
        print(f"\n🌍 目的地: {result.destination} ({result.duration} 天)")
        print(f"💰 预估费用: {result.total_cost_estimate}")
        print("\n📅 每日行程:")
        for day in result.daily_plans:
            print(f"\n[第 {day.day} 天] 天气: {day.weather_forecast}")
            for activity in day.activities:
                print(f"  - {activity.time}: {activity.description} (@ {activity.location})")
        
        print("\n🎒 打包建议:")
        for tip in result.packing_tips:
            print(f"  - {tip}")
            
    except Exception as e:
        print(f"❌ 发生错误: {e}")
