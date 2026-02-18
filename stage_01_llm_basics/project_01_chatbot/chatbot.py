import os
import sys
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化 DeepSeek 客户端
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL")
)

def chat_loop():
    print("🤖 AI 聊天助手已启动 (输入 'exit' 或 'quit' 退出)")
    print("-" * 50)

    # 1. 核心概念：Context Window (上下文窗口)
    # 我们需要维护一个列表，记录这轮对话所有的历史消息
    # 随着对话进行，这个列表会越来越长，直到达到模型的 Context Window 限制
    messages = [
        {"role": "system", "content": "你是一个乐于助人的 AI 助手，请用简洁的中文回答用户的问题。"}
    ]

    while True:
        try:
            # 获取用户输入
            user_input = input("\n👤 你: ").strip()
            
            # 处理退出指令
            if user_input.lower() in ["exit", "quit"]:
                print("\n👋 再见！")
                break
                
            if not user_input:
                continue

            # 2. 记忆管理：将用户输入加入历史记录
            messages.append({"role": "user", "content": user_input})

            print("🤖 AI: ", end="", flush=True)

            # 3. 核心概念：Streaming (流式输出)
            # 设置 stream=True，让模型一个字一个字地吐出结果，提升用户体验
            stream = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                stream=True,
                temperature=0.7 
            )

            full_response = ""
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    print(content, end="", flush=True)
                    full_response += content
            
            print() # 换行

            # 4. 记忆闭环：将 AI 的回复也加入历史记录
            # 这样下一次提问时，AI 才知道自己刚才说了什么
            messages.append({"role": "assistant", "content": full_response})

        except KeyboardInterrupt:
            print("\n👋 程序被强制中断")
            break
        except Exception as e:
            print(f"\n❌ 发生错误: {e}")

if __name__ == "__main__":
    chat_loop()
