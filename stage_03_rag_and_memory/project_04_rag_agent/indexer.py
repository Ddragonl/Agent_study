import os
import logging
import chromadb
import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter
from chromadb.utils import embedding_functions
from huggingface_hub import snapshot_download

# 屏蔽 transformers 的模型加载警告
logging.getLogger("transformers.modeling_utils").setLevel(logging.ERROR)

# 设置 HuggingFace 镜像 (如果你开启了代理，这行代码可以注释掉，直接连接官网)
# os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

# 1. 设置路径
current_dir = os.path.dirname(os.path.abspath(__file__))
# PDF 文件夹路径
pdf_folder = os.path.join(current_dir, "数学建模算法与应用")
db_path = os.path.join(current_dir, "chroma_db")

def load_pdf_content(file_path):
    """使用 PyMuPDF 读取单个 PDF"""
    print(f"📖 正在读取: {os.path.basename(file_path)} ...")
    text = ""
    try:
        doc = fitz.open(file_path)
        # 遍历所有页面 (读取全部内容)
        for page in doc: 
            text += page.get_text() + "\n"
        doc.close()
    except Exception as e:
        print(f"❌ 读取失败 {file_path}: {e}")
        return ""
        
    if len(text) < 10:
        print(f"⚠️ 警告: {os.path.basename(file_path)} 内容过少，可能是图片PDF。")
        return ""
        
    print(f"✅ 读取成功，共 {len(text)} 字符。")
    return text

def split_text(text):
    """切分文本"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n\n", "\n", "。", "！", "？", "；", " ", ""]
    )
    return splitter.split_text(text)

def index_to_chroma(chunks, filename, collection):
    """将切片存入 ChromaDB"""
    if not chunks:
        return

    print(f"💾 正在存入数据库: {filename} ({len(chunks)} 片段)...")
    
    # 构造唯一的 ID: filename_index
    ids = [f"{filename}_{i}" for i in range(len(chunks))]
    metadatas = [{"source": filename} for _ in chunks]
    
    try:
        collection.add(
            documents=chunks,
            ids=ids,
            metadatas=metadatas
        )
    except Exception as e:
        print(f"❌ 存入失败: {e}")

def main():
    # 检查文件夹是否存在
    if not os.path.exists(pdf_folder):
        print(f"❌ 错误: 找不到文件夹 {pdf_folder}")
        return

    # 初始化 ChromaDB (只初始化一次)
    print("⚙️ 初始化向量数据库...")
    chroma_client = chromadb.PersistentClient(path=db_path)
    
    # 使用支持中文的 Embedding 模型
    # shibing624/text2vec-base-chinese 是效果很好的中文模型
    print("📥 正在加载中文 Embedding 模型...")
    
    # 强制下载到本地目录，避免 Windows 缓存软链接问题
    model_name = "shibing624/text2vec-base-chinese"
    local_model_path = os.path.join(current_dir, "model_cache", "text2vec-base-chinese")
    
    if not os.path.exists(local_model_path):
        print(f"⏳ 正在下载模型 {model_name} 到本地目录: {local_model_path}")
        print("💡 提示: 请确保你的代理(VPN)已开启。")
        try:
            snapshot_download(
                repo_id=model_name,
                local_dir=local_model_path,
                local_dir_use_symlinks=False  # 强制不使用软链接
            )
        except Exception as e:
            print(f"❌ 模型下载失败: {e}")
            return

    emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=local_model_path
    )
    
    # 删除旧集合（如果存在），因为 Embedding 模型改变了，维度不同，必须重建
    try:
        chroma_client.delete_collection("math_modeling_rag")
        print("🗑️ 已删除旧的集合 (模型更换)。")
    except:
        pass
    
    collection = chroma_client.get_or_create_collection(
        name="math_modeling_rag",
        embedding_function=emb_fn
    )

    # 获取所有 PDF 文件
    pdf_files = [f for f in os.listdir(pdf_folder) if f.lower().endswith('.pdf')]
    print(f"📂 发现 {len(pdf_files)} 个 PDF 文件。")

    total_chunks = 0
    
    for pdf_file in pdf_files:
        full_path = os.path.join(pdf_folder, pdf_file)
        
        # 1. Load
        content = load_pdf_content(full_path)
        if not content:
            continue
            
        # 2. Split
        chunks = split_text(content)
        total_chunks += len(chunks)
        
        # 3. Embed & Store (按文件分批存入)
        index_to_chroma(chunks, pdf_file, collection)
        
    print(f"\n🎉 所有处理完成！共存入 {total_chunks} 个知识片段。")
    print("现在可以运行 rag.py 进行提问了。")

if __name__ == "__main__":
    main()
