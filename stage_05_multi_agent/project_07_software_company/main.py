import os
from dotenv import load_dotenv
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# 加载环境变量
load_dotenv()

# 1. 配置 LLM
config_list = [
    {
        "model": "deepseek-chat",
        "api_key": os.getenv("DEEPSEEK_API_KEY"),
        "base_url": "https://api.deepseek.com"
    }
]

llm_config = {
    "config_list": config_list,
    "temperature": 0.7,
}

# 2. 定义角色 (Agents)

# 2.1 产品经理 (Product Manager)
# 职责: 分析需求，定义产品功能，验收代码。
pm = AssistantAgent(
    name="Product_Manager",
    description="产品经理，负责需求分析和验收。",
    system_message="""
    你是一名专业的产品经理。
    你的职责:
    1.  接收用户的模糊需求，将其转化为清晰的功能列表。
    2.  根据工程师的代码结果，验收是否符合需求。
    3.  如果符合，回复 "TERMINATE"；如果不符合，指出问题并要求修改。
    """,
    llm_config=llm_config,
)

# 2.2 工程师 (Engineer)
# 职责: 编写代码，修复 Bug。
engineer = AssistantAgent(
    name="Engineer",
    description="Python 工程师，负责编写代码和修复 Bug。能够安装依赖库。",
    system_message="""
    你是一名资深的 Python 工程师。
    你的职责:
    1.  根据产品经理的需求，编写高质量的 Python 代码。
    2.  代码必须包含完整的注释和错误处理。
    3.  **关键优化**: 对于 GUI 或 游戏 等交互式程序，必须提供一个 **无头模式(Headless)的自动化测试脚本** (例如 `test_game.py`)。
        - 在 Pygame 中，必须在 `import pygame` 之前设置 `os.environ["SDL_VIDEODRIVER"] = "dummy"` 来禁止显示窗口。
        - 脚本必须模拟游戏循环（例如运行 100 帧），并在每一步打印游戏状态（如蛇的位置、分数）。
        - 脚本必须在测试完成后自动退出，并返回 exit code 0。
        - **绝对不要依赖人工关闭窗口**！User_Proxy 看不到屏幕，只能读取 stdout 日志。
    4.  **中文支持**: 如果代码中包含中文输出（如绘图标签、GUI 文本），**必须**显式设置中文字体，否则会显示乱码（方框）。
        - Matplotlib: `plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'SimSun']` 以及 `plt.rcParams['axes.unicode_minus'] = False`
        - Pygame: 使用 `pygame.font.SysFont('microsoftyahei', size)` 或类似系统字体。
    5.  如果用户代理 (User Proxy) 报告了运行错误，你需要根据错误信息修复代码。
        - 如果是 ModuleNotFoundError，请生成安装命令 (例如 pip install xxx)。
    6.  输出代码时，请使用 ```python 代码块 ``` 或 ```sh 代码块 ``` (用于安装库) 格式。
    7.  不要在代码块之外回复过多废话，直接给代码。
    8.  **重要**: 每次回复只提供一个代码块或简短的确认。代码提供后，请等待 User_Proxy 执行，不要继续说话。
    """,
    llm_config=llm_config,
)

# 2.3 用户代理 (User Proxy)
# 职责: 代表用户执行代码，提供反馈。
user_proxy = UserProxyAgent(
    name="User_Proxy",
    description="用户代理，负责执行代码并反馈结果。一旦看到代码块，必须立即执行。",
    system_message="""
    你是一名代码执行者。
    你的职责:
    1.  执行工程师提供的代码 (Python 或 Shell)。
    2.  如果代码运行报错，自动把错误信息反馈给工程师。
    3.  如果代码运行成功，把结果反馈给产品经理。
        - 如果执行的是测试脚本且通过，请强调"自动化测试通过"。
    4.  **重要**: 看到代码块时，你的优先级最高，必须立即执行代码。
    """,
    human_input_mode="NEVER",  # 不需要人类干预，全自动执行
    max_consecutive_auto_reply=10,  # 最多自动回复 10 次，防止死循环
    is_termination_msg=lambda x: "TERMINATE" in x.get("content", ""),
    code_execution_config={
        "work_dir": "workspace",  # 代码执行目录
        "use_docker": False,      # 本地执行 (注意安全)
    },
)

# 3. 创建群聊 (Group Chat)
# 让这三个角色在一个群里交流
groupchat = GroupChat(
    agents=[user_proxy, pm, engineer], 
    messages=[], 
    max_round=12  # 最多聊 12 轮
)

manager = GroupChatManager(groupchat=groupchat, llm_config=llm_config)

# 4. 启动项目
if __name__ == "__main__":
    # 创建工作目录
    if not os.path.exists("workspace"):
        os.makedirs("workspace")
        
    print("="*50)
    print("🤖 虚拟软件开发团队 (基于 Microsoft AutoGen)")
    print("="*50)
    
    import sys
    
    if len(sys.argv) > 1:
        task = sys.argv[1]
    else:
        try:
            # 尝试交互式输入
            print("\n请输入你的需求 (直接回车使用默认值):")
            user_input = input("需求 > ").strip()
            if user_input:
                task = user_input
            else:
                task = ""
        except (EOFError, OSError):
            # 非交互式环境
            task = ""
    
    if not task:
        task = "写一个简单的贪吃蛇游戏，使用 pygame 库。注意：1. 必须提供一个无头模式(Headless)的自动化测试脚本(test_game.py)，使用 SDL_VIDEODRIVER='dummy'。2. 必须处理中文显示问题，确保 GUI 中不出现乱码。"
        print(f"\n⚠️ 使用默认需求: {task}")
    else:
        print(f"\n✅ 接收到需求: {task}")
    
    print(f"\n🚀 开始执行任务: {task}...\n")
    
    # 由 User Proxy 发起对话
    user_proxy.initiate_chat(
        manager,
        message=task,
    )
