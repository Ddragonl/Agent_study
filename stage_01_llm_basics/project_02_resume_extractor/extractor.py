import os
import sys
import json
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import List, Optional

# 加载环境变量
# 假设 .env 文件在项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv(os.path.join(project_root, '.env'))

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL")
)

# 1. 定义我们想要的数据结构 (Pydantic Model)
# 这就像是给 LLM 一个填空题的模板
class Education(BaseModel):
    school: str = Field(..., description="学校名称")
    major: str = Field(..., description="专业")
    degree: str = Field(..., description="学位，如本科、硕士")
    year: str = Field(..., description="毕业年份或就读时间段")

class WorkExperience(BaseModel):
    company: str = Field(..., description="公司名称")
    role: str = Field(..., description="职位")
    description: str = Field(..., description="工作描述摘要")

class Resume(BaseModel):
    name: str = Field(..., description="候选人姓名")
    email: Optional[str] = Field(None, description="电子邮箱")
    phone: Optional[str] = Field(None, description="联系电话")
    skills: List[str] = Field(..., description="技能列表")
    education: List[Education] = Field(..., description="教育背景列表")
    work_experience: List[WorkExperience] = Field(..., description="工作经历列表")

def extract_resume_info(file_path):
    # 2. 读取简历文本
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            resume_content = f.read()
    except FileNotFoundError:
        print(f"错误: 找不到文件 {file_path}")
        return

    print(f"正在分析简历: {file_path} ...")

    # 3. 构造 Prompt
    # 关键点：告诉模型我们要 JSON 格式，并且遵循 Pydantic 的 Schema
    # 注意：虽然 DeepSeek 支持 JSON Mode，但我们也可以通过 System Prompt 强力约束
    
    system_prompt = f"""
    你是一个专业的简历解析助手。请从用户的简历文本中提取关键信息。
    请严格按照以下 JSON 格式输出，不要包含任何 Markdown 格式标记（如 ```json ... ```），只输出纯 JSON 字符串。
    
    目标 JSON 结构定义如下:
    {json.dumps(Resume.model_json_schema(), indent=2, ensure_ascii=False)}
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": resume_content}
    ]

    # 4. 调用 API
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            temperature=0.0, # 数据提取任务通常设为 0，保证稳定
            response_format={ "type": "json_object" } # 启用 JSON 模式
        )
        
        result_json = response.choices[0].message.content
        
        # 5. 解析并验证数据
        # 将 JSON 字符串转换为 Python 对象，并用 Pydantic 验证
        resume_data = Resume.model_validate_json(result_json)
        
        # 6. 打印结果
        print("\n✅ 提取成功！结构化数据如下：\n")
        print(json.dumps(resume_data.model_dump(), indent=2, ensure_ascii=False))
        
        return resume_data

    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        # 如果是 JSON 解析失败，打印原始返回内容以便调试
        if 'result_json' in locals():
            print(f"原始返回内容: {result_json}")

if __name__ == "__main__":
    # 获取当前脚本所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    resume_path = os.path.join(current_dir, "resume.txt")
    
    extract_resume_info(resume_path)
