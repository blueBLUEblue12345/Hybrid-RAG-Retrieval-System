from pydantic import BaseModel, Field
from typing import Optional, List


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    token: str


class UserMeResponse(BaseModel):
    user_id: str
    username: str
    email: str
    role: str
    django_user_id: Optional[str] = None


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    role: str
    is_active: bool
    created_at: str


class UserUpdateRequest(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int


class DocumentResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: int
    status: str
    chunk_count: int
    created_at: str


class DocumentListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int


class KBCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None


class KBResponse(BaseModel):
    id: str
    user_id: str
    name: str
    description: Optional[str] = None
    document_count: int
    created_at: str
    updated_at: str


class KBListResponse(BaseModel):
    knowledge_bases: List[KBResponse]
    total: int


class KBDocListResponse(BaseModel):
    documents: List[DocumentResponse]
    total: int


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4096)
    session_id: Optional[str] = None
    kb_id: Optional[str] = None
    deep_thinking: bool = False


class ChatSessionResponse(BaseModel):
    id: str
    user_id: str
    title: Optional[str] = None
    created_at: str
    updated_at: str


class ChatMessageResponse(BaseModel):
    id: int
    role: str
    content: str
    sources: Optional[List[str]] = None
    created_at: str


class RetrievalRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1024)
    kb_id: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)


class RetrievalResult(BaseModel):
    doc_id: str
    score: float
    content: str
    source: str
    bm25_score: Optional[float] = None
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None


class RetrievalResponse(BaseModel):
    results: List[RetrievalResult]
    query: str
    retrieval_time_ms: float


class HealthResponse(BaseModel):
    status: str
    version: str


class DjangoUserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)


class VectorSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1024)
    kb_id: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class VectorSearchResult(BaseModel):
    doc_id: str
    content: str
    filename: str
    chunk_idx: int
    distance: float


class VectorSearchResponse(BaseModel):
    results: List[VectorSearchResult]
    query: str
    kb_id: str
