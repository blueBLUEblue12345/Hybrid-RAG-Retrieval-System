import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 数据库配置 (MySQL 8)
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://rag_user:RagService%402026@127.0.0.1:3306/rag_service")
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma"
UPLOAD_DIR = DATA_DIR / "uploads"
BM25_INDEX_DIR = DATA_DIR / "bm25_index"

# 确保目录存在
for d in [DATA_DIR, CHROMA_DIR, UPLOAD_DIR, BM25_INDEX_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# JWT配置
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "rag-secret-key-change-in-production-2026")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_SECONDS = 86400  # 24h
JWT_REFRESH_EXPIRE_SECONDS = 604800  # 7天
JWT_REFRESH_THRESHOLD = 3600  # 1h

# 模型提供商配置
# 可选值: ollama | dashscope
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
EMBEDDING_PROVIDER = os.getenv("EMBEDDING_PROVIDER", "ollama")

# Ollama配置
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_LLM_MODEL = os.getenv("OLLAMA_LLM_MODEL", "qwen2.5:7b")
OLLAMA_EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "qwen3-embedding:8b")

# 阿里云DashScope配置（OpenAI兼容模式）
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
DASHSCOPE_BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
DASHSCOPE_LLM_MODEL = os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus")
DASHSCOPE_EMBEDDING_MODEL = os.getenv("DASHSCOPE_EMBEDDING_MODEL", "text-embedding-v3")
DASHSCOPE_EMBEDDING_DIM = int(os.getenv("DASHSCOPE_EMBEDDING_DIM", "1024"))

# 兼容旧配置名
LLM_MODEL = os.getenv("LLM_MODEL", OLLAMA_LLM_MODEL)
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", OLLAMA_EMBEDDING_MODEL)

# 检索配置
BM25_K1 = 1.5
BM25_B = 0.75
RRF_K = 60
RRF_WEIGHTS = {"bm25": 1.0, "vector": 1.2, "keyword": 0.8}
FINAL_TOP_K = 5
VECTOR_TOP_K = 20
VECTOR_SCORE_THRESHOLD = 0.3

# 分块配置
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Redis配置
REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

# 文件上传配置
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".xlsx", ".pptx", ".csv"}

# ChromaDB配置
CHROMA_COLLECTION_PREFIX = "kb_"

# Django用户服务配置
USER_AUTH_BACKEND = os.getenv("USER_AUTH_BACKEND", "local")  # local | django
DJANGO_USER_SERVICE_URL = os.getenv("DJANGO_USER_SERVICE_URL", "http://127.0.0.1:8080")
DJANGO_API_KEY = os.getenv("DJANGO_API_KEY", "")
