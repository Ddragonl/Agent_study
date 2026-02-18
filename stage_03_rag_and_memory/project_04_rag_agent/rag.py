import os
import logging
import chromadb
from openai import OpenAI
from dotenv import load_dotenv
from chromadb.utils import embedding_functions
from huggingface_hub import snapshot_download

# 屏蔽 transformers 的模型加载警告
logging.getLogger("transformers.modeling_utils").setLevel(logging.ERROR)

# 加载环境变量
load_dotenv()

# 设置 HuggingFace 镜像
# os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

# 配置 DeepSeek API
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# 路径设置
current_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(current_dir, "chroma_db")

# 初始化 Chroma 客户端 (只需一次)
chroma_client = chromadb.PersistentClient(path=db_path)

# 加载中文 Embedding 模型
current_dir = os.path.dirname(os.path.abspath(__file__))
local_model_path = os.path.join(current_dir, "model_cache", "text2vec-base-chinese")

# 确保模型已下载 (理论上 indexer.py 已经下载了，但为了安全起见这里也检查一下)
if not os.path.exists(local_model_path):
    print(f"⚠️ 未找到本地模型，尝试下载到: {local_model_path}")
    snapshot_download(
        repo_id="shibing624/text2vec-base-chinese",
        local_dir=local_model_path,
        local_dir_use_symlinks=False
    )

emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name=local_model_path
)

try:
    collection = chroma_client.get_collection(
        name="math_modeling_rag",
        embedding_function=emb_fn
    )
except Exception as e:
    collection = None
    print("⚠️ 警告: 尚未找到知识库集合 'math_modeling_rag'。请先运行 indexer.py！")

def query_rag(question):
    if not collection:
        print("错误: 知识库未初始化。")
        return

    print(f"\n🔍 正在检索知识库: '{question}' ...")
    
    # 3. 检索 (Retrieval)
    results = collection.query(
        query_texts=[question],
        n_results=5  # 增加返回数量到 5，提供更多上下文
    )
    
    # 提取检索到的文本
    if not results["documents"] or not results["documents"][0]:
        print("未找到相关文档。")
        return

    documents = results["documents"][0]
    
    context = "\n\n".join(documents)
    print(f"📄 检索到 {len(documents)} 个相关片段")
    
    # 4. 生成 (Generation)
    prompt = f"""
你是一个专业的数学建模助手。请基于以下检索到的上下文 (Context) 回答用户的问题。
如果上下文中没有相关信息，请诚实地说不知道，不要编造。

上下文:
{context}

问题:
{question}
"""

    print("🤖 正在思考并生成回答...\n" + "="*50)
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        stream=True
    )
    
    full_response = ""
    for chunk in response:
        if chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            print(content, end="", flush=True)
            full_response += content
    print("\n" + "="*50)

def main():
    print("📚 数学建模知识库助手 (RAG) 已启动！")
    print("输入 'quit' 或 'exit' 退出。")
    
    while True:
        question = input("\n请输入你的问题: ")
        if question.lower() in ["quit", "exit"]:
            break
        
        if not question.strip():
            continue
            
        query_rag(question)

if __name__ == "__main__":
    main()
