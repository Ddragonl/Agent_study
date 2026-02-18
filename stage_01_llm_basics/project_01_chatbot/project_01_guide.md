# 项目 1: 命令行智能聊天机器人

## 🎯 项目目标
构建一个具备 **上下文记忆 (Context Memory)** 和 **流式输出 (Streaming)** 能力的 AI 聊天机器人。这是理解 Agent 记忆机制的第一步。

## 🛠️ 核心代码解析

### 1. 记忆列表 (The Context Window)
LLM (大语言模型) 本身是**无状态**的。它不记得你上一句话说了什么。
为了实现"对话"，我们需要在本地维护一个列表 `messages`，把所有历史记录都发给它。

```python
messages = [
    {"role": "system", "content": "你是一个乐于助人的 AI 助手..."},
    {"role": "user", "content": "你好"},
    {"role": "assistant", "content": "你好！有什么我可以帮你的吗？"}
]
```

每次请求时，我们都把这个完整的列表传给 API：
```python
client.chat.completions.create(..., messages=messages)
```

### 2. 流式输出 (Streaming)
设置 `stream=True` 后，API 不会等待生成全部完成后再返回，而是会像打字机一样，生成一个字就返回一个字。
我们需要用 `for` 循环来接收这些碎片 (Chunks) 并实时打印。

```python
for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

## 🚀 如何运行
在项目根目录下，运行以下命令：

```bash
.venv\Scripts\python stage_01_llm_basics/project_01_chatbot/chatbot.py
```

## 📝 练习与思考
1.  试着和它聊 5 轮以上，看看它是否记得你第一句话说的是什么？
2.  **挑战**: 如果一直聊下去，`messages` 列表会越来越长，最终超过模型的 Context Window (例如 32k tokens) 导致报错。你想想看，应该怎么解决这个问题？(提示：滑动窗口、摘要记忆)
