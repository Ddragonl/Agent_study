# 项目 2: 智能简历结构化提取工具

## 🎯 项目目标
Agent 的核心能力之一是调用工具，而调用工具的前提是模型能准确地输出结构化参数（JSON）。
本项目将演示如何利用 **Pydantic** 定义数据模型，并结合 **JSON Mode**，将非结构化的简历文本（如 PDF/Txt）转化为结构化的 JSON 数据。

## 🛠️ 核心技术点

### 1. Pydantic 定义数据模型
我们使用 Pydantic 来定义我们期望的 JSON 结构。这不仅作为验证工具，还可以直接转换成 JSON Schema 喂给 LLM。

```python
class Resume(BaseModel):
    name: str = Field(..., description="候选人姓名")
    skills: List[str] = Field(..., description="技能列表")
    education: List[Education]
    work_experience: List[WorkExperience]
```

### 2. System Prompt 约束
我们在 System Prompt 中明确要求模型输出 JSON，并把我们的 Schema 塞进去。

```python
system_prompt = f"""
请严格按照以下 JSON 格式输出:
{json.dumps(Resume.model_json_schema(), indent=2)}
"""
```

### 3. JSON Mode
调用 API 时开启 JSON 模式，确保模型不会输出多余的废话。

```python
client.chat.completions.create(
    ...,
    response_format={ "type": "json_object" }
)
```

## 🚀 如何运行
1.  确保 `resume.txt` 在项目文件夹中。
2.  在项目根目录下，运行以下命令：

```bash
.venv\Scripts\python stage_01_llm_basics/project_02_resume_extractor/extractor.py
```
