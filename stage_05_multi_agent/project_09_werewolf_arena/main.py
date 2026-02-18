# -*- coding: utf-8 -*-
"""
Project 9: AI 狼人杀竞技场 (AgentScope Demo)
展示 AgentScope 的多智能体协作与对抗能力。
"""
import os
import sys
import random
import asyncio
from typing import List, Optional, Union

# 添加项目根目录到 sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from dotenv import load_dotenv
import agentscope
from agentscope.agent import ReActAgent
from agentscope.message import Msg
from agentscope.pipeline import MsgHub
from agentscope.model import OpenAIChatModel
from agentscope.formatter import DeepSeekChatFormatter
# from agentscope.pipelines.functional import element_all # Removed as functional pipeline might not be needed or path is wrong

# 加载环境变量
load_dotenv()

# ==========================================
# 1. 配置与初始化
# ==========================================

model = OpenAIChatModel(
    model_name="deepseek-chat",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    client_kwargs={"base_url": "https://api.deepseek.com"},
)
formatter = DeepSeekChatFormatter()

agentscope.init()

# ==========================================
# 2. 定义角色 Agent
# ==========================================

class WerewolfPlayer(ReActAgent):
    """
    狼人杀玩家基类。
    """
    def __init__(self, name: str, role: str, goal: str):
        sys_prompt = f"""你是一名【{role}】。
你的目标是：{goal}
当前状态：存活。
请根据场上局势进行发言。发言要简短有力，不要长篇大论。
如果你是狼人，请伪装成好人。
如果你是神职，请在合适的时机通过发言透露信息。
"""
        super().__init__(name=name, sys_prompt=sys_prompt, model=model, formatter=formatter)
        self.role = role
        self.is_alive = True

    async def reply(self, msg: Optional[Union[Msg, List[Msg]]] = None) -> Msg:
        if not self.is_alive:
            return Msg(self.name, content="（已死亡，无法发言）", role="assistant")
        return await super().reply(msg=msg)

# ==========================================
# 3. 游戏流程控制
# ==========================================

async def run_game():
    print("🌕 AI 狼人杀竞技场 (AgentScope) 正在初始化...")
    
    # 创建玩家
    # 注意：model_config_name 必须与 init 中的 config_name 一致
    players = []
    
    # 2名狼人
    players.append(WerewolfPlayer("狼人A", "狼人", "杀死所有神职或平民，伪装自己。"))
    players.append(WerewolfPlayer("狼人B", "狼人", "配合队友，混淆视听，生存下去。"))
    
    # 2名平民
    players.append(WerewolfPlayer("平民A", "平民", "找出狼人，投票放逐他们。"))
    players.append(WerewolfPlayer("平民B", "平民", "分析发言，不要被误导。"))
    
    # 1名预言家
    players.append(WerewolfPlayer("预言家", "预言家", "每晚查验身份，带领好人胜利。"))
    
    # 1名女巫
    players.append(WerewolfPlayer("女巫", "女巫", "合理使用药水，保护好人。"))

    # 打乱顺序
    random.shuffle(players)
    print(f"🎮 玩家入场顺序: {[p.name for p in players]}")

    # ------------------------------------------
    # 第一夜 (Night Phase)
    # ------------------------------------------
    print("\n🌃 天黑请闭眼... (Night Phase)")
    
    # 狼人私聊环节 (使用 msghub 创建私密频道)
    werewolves = [p for p in players if p.role == "狼人"]
    
    # msghub 会自动广播消息给 participants
    # announcement 会作为 system message 插入
    async with MsgHub(participants=werewolves, announcement=Msg("上帝", "狼人请睁眼，请商量今晚的战术。", role="system")):
        for ww in werewolves:
            await ww()
    
    print("✅ 狼人确认战术完毕。")

    # ------------------------------------------
    # 第一天 (Day Phase)
    # ------------------------------------------
    print("\n☀️ 天亮了... (Day Phase)")
    print("昨晚是平安夜。现在开始轮流发言。")

    # 所有玩家在同一个频道发言
    async with MsgHub(participants=players, announcement=Msg("上帝", "请大家轮流发言，寻找狼人。", role="system")):
        for player in players:
            await player()

    # ------------------------------------------
    # 投票环节 (Voting Phase)
    # ------------------------------------------
    print("\n🗳️ 开始投票... (Voting Phase)")
    
    votes = {}
    
    for player in players:
        if player.is_alive:
            # 构造投票 Prompt (作为用户指令传入)
            vote_prompt = Msg("上帝", f"请投票。你觉得谁是狼人？只回答一个名字（例如：{players[0].name}）。", role="user")
            
            # 获取回复 (reply 会自动处理 memory)
            vote_msg = await player(vote_prompt)
            content = vote_msg.content
            
            # 简单的解析逻辑 (提取名字)
            voted = None
            for p in players:
                if p.name in content:
                    voted = p.name
                    break
            
            if voted:
                votes[voted] = votes.get(voted, 0) + 1
                print(f"👉 {player.name} 投给了 {voted}")
            else:
                print(f"😶 {player.name} 弃票")

    # 结算
    if votes:
        eliminated = max(votes, key=votes.get)
        print(f"\n🚫 玩家 【{eliminated}】 被放逐！")
    else:
        print("\n☮️ 无人被放逐。")

    print("\n🏁 游戏演示结束 (Game Over Demo)")

if __name__ == "__main__":
    asyncio.run(run_game())
