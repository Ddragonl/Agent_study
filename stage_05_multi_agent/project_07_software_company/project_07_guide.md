# 项目 6: 虚拟软件开发公司 (Virtual Software Company)

> **项目目标**：组建一个由 **Microsoft AutoGen** 驱动的虚拟团队，自动完成需求分析、编码和测试。

## 1. 为什么这个项目很酷？
在这个项目中，你可以当“老板”。你只需要发号施令："给我写一个贪吃蛇游戏"，你的 AI 员工们就会开始干活：
1.  **产品经理** 会确认需求。
2.  **工程师** 会编写代码。
3.  **用户代理 (User Proxy)** 会帮你自动运行代码，如果有 Bug，会自动把报错信息发回给工程师。
4.  工程师收到报错，会自动修复 Bug，直到代码完美运行。

这一切都是全自动的！

## 2. 核心角色

*   **User Proxy (用户代理)**: 
    *   代表你（人类）。
    *   负责 **执行代码** (Execute Code)。
    *   负责 **提供反馈** (Human Feedback)。
    *   如果在 `NEVER` 模式下，它会自动把执行结果（比如报错信息）发给其他 Agent。

*   **Assistant Agent (助手)**:
    *   扮演特定角色（如工程师、产品经理）。
    *   负责 **思考和编写代码**。
    *   它不能执行代码，只能建议代码。

## 3. 快速开始

### 3.1 安装依赖
确保你已经安装了 `pyautogen`：
```bash
pip install pyautogen
```

### 3.2 运行项目
```bash
python stage_05_multi_agent/project_06_software_company/main.py
```

## 4. 关键配置

### Docker 执行环境 (推荐)
AutoGen 默认推荐在 Docker 容器中运行生成的代码，以保证安全。
但在本项目中，为了简化流程，我们将配置为 **本地进程执行** (Local Process)。
**注意**: 请仔细检查生成的代码，确保没有恶意操作（如删除文件）。

### 终止条件
我们设置了一个 `is_termination_msg` 函数。当 Agent 回复 "TERMINATE" 时，对话结束。

## 5. 进阶玩法
*   **增加角色**: 添加一个 `QA` 角色，负责编写测试用例。
*   **群聊模式**: 使用 `GroupChat` 和 `GroupChatManager` 让 3 个以上的 Agent 一起开会。
