from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, documents, chat, users, knowledge, retrieval
from app.core.database import init_db
from app.services.chroma_service import chroma_service

app = FastAPI(title="RAG对话系统", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Type", "Cache-Control"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户管理"])
app.include_router(documents.router, prefix="/api/documents", tags=["文档管理"])
app.include_router(knowledge.router, prefix="/api/knowledge", tags=["知识库"])
app.include_router(chat.router, prefix="/api/chat", tags=["对话"])
app.include_router(retrieval.router, prefix="/api/retrieval", tags=["检索"])


@app.on_event("startup")
async def startup():
    init_db()
    chroma_service.ensure_initialized()


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "version": "2.0.0"}
