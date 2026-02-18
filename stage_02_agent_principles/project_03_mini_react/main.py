import re
import os
import json
from dotenv import load_dotenv
from openai import OpenAI

# 加载环境变量
load_dotenv()
client = OpenAI(api_key=os.getenv("DEEPSEEK_API_KEY"), base_url=os.getenv("DEEPSEEK_BASE_URL"))

# --- 1. 定义工具 (Tools) ---

def get_weather(city_name):
    """查询天气工具。实际项目中应调用真实 API，这里模拟返回。"""
    print(f"  [系统日志] 正在查询 {city_name} 的天气...")
    # 模拟数据
    mock_data = {
        "Beijing": "25°C",
        "Shanghai": "22°C",
        "New York": "15°C",
        "北京": "25°C",
        "上海": "22°C"
    }
    return mock_data.get(city_name, "未知城市，无法查询天气")

def calculate(expression):
    """计算器工具。"""
    print(f"  [系统日志] 正在计算: {expression}")
    try:
        # 注意: eval 在生产环境中极度危险，仅用于教学演示
        return str(eval(expression))
    except Exception as e:
        return f"计算错误: {str(e)}"

# 工具注册表
tools_map = {
    "get_weather": get_weather,
    "calculate": calculate
}

# --- 2. 定义 ReAct Prompt ---

REACT_PROMPT = """
请尽你所能回答以下问题。你可以使用以下工具：

{tool_descs}

请使用以下格式：

问题: 你需要回答的输入问题
思考: 你应该总是思考接下来该做什么
行动: 你采取的行动，必须是 [{tool_names}] 之一
行动输入: 行动的输入参数
观察: 行动的结果
... (这个 思考/行动/行动输入/观察 的循环可以重复 N 次)
思考: 我现在知道最终答案了
最终答案: 针对原始问题的最终答案

开始！

问题: {query}
"""

def build_tool_desc():
    desc = []
    for name, func in tools_map.items():
        desc.append(f"{name}: {func.__doc__}")
    return "\n".join(desc)

# --- 3. Agent 核心类 ---

class MiniReActAgent:
    def __init__(self, model="deepseek-chat"):
        self.model = model
    
    def chat(self, query):
        # 1. 构建初始 Prompt
        tool_descs = build_tool_desc()
        tool_names = ", ".join(tools_map.keys())
        prompt = REACT_PROMPT.format(tool_descs=tool_descs, tool_names=tool_names, query=query)
        
        messages = [{"role": "user", "content": prompt}]
        
        step_count = 0
        max_steps = 10 # 防止死循环
        
        while step_count < max_steps:
            print(f"\n--- Step {step_count + 1} ---")
            
            # 2. 调用 LLM
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                stop=["观察:"] # 关键：让模型生成到 观察 前停止，等待我们填入结果
            )
            
            llm_output = response.choices[0].message.content
            print(f"🤖 Agent: {llm_output}")
            
            # 将 LLM 的输出追加到历史记录
            messages.append({"role": "assistant", "content": llm_output})
            
            # 3. 解析 Action
            # 寻找 "最终答案"
            if "最终答案:" in llm_output:
                return llm_output.split("最终答案:")[-1].strip()
            
            # 寻找 "行动: ... 行动输入: ..."
            action_match = re.search(r"行动:\s*(.*?)\n行动输入:\s*(.*)", llm_output, re.DOTALL)
            
            if action_match:
                action_name = action_match.group(1).strip()
                action_input = action_match.group(2).strip()
                
                # 4. 执行工具
                if action_name in tools_map:
                    tool_func = tools_map[action_name]
                    observation = tool_func(action_input)
                else:
                    observation = f"Error: Tool '{action_name}' not found."
                
                print(f"🔍 观察: {observation}")
                
                # 5. 将结果反馈给 LLM
                # 注意：我们要把 Observation 作为 user 消息或者追加到 prompt 中继续
                # 在 ReAct 模式中，通常是直接拼接文本。这里为了简单，我们用 user role 模拟 observation
                messages.append({"role": "user", "content": f"观察: {observation}"})
                
            else:
                # 如果模型没有输出 Action 也没有 Final Answer，可能是在思考，或者格式错了
                # 我们可以强制它继续
                print("Agent 似乎还在思考或格式有误...")
                messages.append({"role": "user", "content": "请继续。如果你有了答案，请输出 '最终答案:'。"})
            
            step_count += 1
            
        return "Task limit reached without final answer."

# --- 4. 运行入口 ---

if __name__ == "__main__":
    agent = MiniReActAgent()
    
    print("🧠 Mini-ReAct Agent 已启动！")
    print("支持工具: get_weather (模拟), calculate (计算器)")
    print("示例: 查询北京的天气，然后计算 100 + 温度 是多少？")
    
    while True:
        query = input("\n👤 请输入问题 (输入 exit 退出): ")
        if query.lower() in ["exit", "quit"]:
            break
        
        final_answer = agent.chat(query)
        print(f"\n✅ 最终答案: {final_answer}")
