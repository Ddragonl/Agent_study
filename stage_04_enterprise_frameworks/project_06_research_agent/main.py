import os
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END

# 加载环境变量
load_dotenv()

# 1. 定义状态 (State)
class AgentState(TypedDict):
    topic: str              # 用户的主题
    plan: str               # 写作大纲
    draft: str              # 当前草稿
    critique: str           # 批评意见
    revision_number: int    # 当前修改次数
    max_revisions: int      # 最大修改次数限制

# 2. 初始化 LLM (DeepSeek)
# 注意: DeepSeek API 兼容 OpenAI 格式
llm = ChatOpenAI(
    model="deepseek-chat", 
    openai_api_key=os.getenv("DEEPSEEK_API_KEY"), 
    openai_api_base="https://api.deepseek.com",
    temperature=0.7
)

# 3. 定义节点 (Nodes)

def plan_node(state: AgentState):
    """策划节点: 生成大纲"""
    print(f"--- [Planner] 正在为主题 '{state['topic']}' 生成大纲 ---")
    messages = [
        SystemMessage(content="你是一名专业的内容策略师。你的目标是为博客文章创建一个详细的大纲。"),
        HumanMessage(content=f"请为这个主题创建一个大纲: {state['topic']}")
    ]
    response = llm.invoke(messages)
    return {"plan": response.content}

def write_node(state: AgentState):
    """写作节点: 撰写或修改草稿"""
    print(f"--- [Writer] 正在撰写草稿 (第 {state['revision_number'] + 1} 版) ---")
    
    # 区分初稿和修改稿的 Prompt
    if state['revision_number'] == 0:
        content = f"根据这个大纲写一篇博客文章:\n\n{state['plan']}"
    else:
        content = f"这是你之前的草稿:\n{state['draft']}\n\n这是主编的修改意见:\n{state['critique']}\n\n请根据意见修改并重写这篇文章。"

    messages = [
        SystemMessage(content="你是一名专业的技术作家。文风通俗易懂，逻辑严密。"),
        HumanMessage(content=content)
    ]
    response = llm.invoke(messages)
    return {
        "draft": response.content, 
        "revision_number": state['revision_number'] + 1
    }

def critique_node(state: AgentState):
    """批评节点: 检查文章质量"""
    print("--- [Critique] 正在审阅草稿 ---")
    messages = [
        SystemMessage(content="你是一名严格的主编。请指出文章中的逻辑漏洞、啰嗦的部分或缺失的信息。如果文章已经非常完美，只需回复 'PERFECT'。"),
        HumanMessage(content=f"请审阅这篇草稿:\n{state['draft']}")
    ]
    response = llm.invoke(messages)
    return {"critique": response.content}

# 4. 定义边 (Edges) 和 条件逻辑

def should_continue(state: AgentState):
    """决定下一步: 继续修改还是结束"""
    critique = state.get("critique", "")
    
    # 如果达到最大修改次数，强制结束
    if state["revision_number"] >= state["max_revisions"]:
        print("--- [System] 已达到最大修改次数，停止 ---")
        return END
    
    # 如果主编满意，提前结束
    if "PERFECT" in critique.upper():
        print("--- [System] 主编已通过，停止 ---")
        return END
    
    print("--- [System] 需要进一步修改 ---")
    return "writer"

# 5. 构建图 (Graph)
workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("planner", plan_node)
workflow.add_node("writer", write_node)
workflow.add_node("critique", critique_node)

# 添加边
workflow.set_entry_point("planner")         # 入口是 Planner
workflow.add_edge("planner", "writer")      # Plan -> Write
workflow.add_edge("writer", "critique")     # Write -> Critique

# 添加条件边: Critique -> (Writer or End)
workflow.add_conditional_edges(
    "critique", 
    should_continue, 
    {
        "writer": "writer",
        END: END
    }
)

# 编译图
app = workflow.compile()

# 6. 运行主程序
if __name__ == "__main__":
    print("="*50)
    print("🤖 AI 智能写作助手 (基于 LangGraph)")
    print("="*50)
    
    # 获取用户输入
    user_topic = input("请输入你要写作的主题 (直接回车使用默认主题): ").strip()
    
    if not user_topic:
        user_topic = "Agentic AI (智能体人工智能) 在 2025 年的发展趋势"
        print(f"⚠️ 未检测到输入，将使用默认主题: {user_topic}")
    
    # 初始状态
    initial_state = {
        "topic": user_topic,
        "max_revisions": 2, # 最多修改 2 次
        "revision_number": 0,
        "plan": "",
        "draft": "",
        "critique": ""
    }
    
    print(f"\n🚀 开始策划与写作: {user_topic}...")
    
    # 运行图
    final_state = app.invoke(initial_state)
    
    print("\n" + "="*50)
    print("✅ 最终完成的稿件:")
    print("="*50)
    print(final_state["draft"])
    print("="*50)
