# RAG对话系统

> 基于混合检索的企业级智能对话系统，支持 BM25、向量语义检索和关键词检索三路召回 + RRF 融合排序

---

## 项目概述

RAG对话系统是一个基于检索增强生成（Retrieval-Augmented Generation）架构的智能对话平台。系统支持多格式文档上传、混合检索（BM25 + 向量语义 + 关键词三路召回）、SSE流式对话响应，并提供完整的用户认证、知识库管理和文档管理功能。

### 核心特性

- **混合检索**：BM25 + 向量检索 + 关键词检索三路召回，通过 RRF（Reciprocal Rank Fusion）算法融合排序
- **ChromaDB向量存储**：持久化向量索引，支持高效相似度检索，按知识库隔离
- **模型灵活切换**：支持本地 Ollama 与阿里云 DashScope 双模式，配置切换无需修改代码
- **深度思考模式**：对话支持开启深度思考，系统按四步框架（理解问题→分析资料→多角度推理→综合结论）进行深度分析
- **对话历史持久化**：切换页面后自动恢复上次对话，localStorage 持久化会话状态
- **多格式解析**：支持 PDF、DOCX、TXT、Markdown、Excel、PPTX、CSV 等格式
- **流式响应**：SSE 实时推送，首字延迟 < 500ms
- **知识库管理**：支持多知识库、文档分组管理、多租户隔离
- **角色权限控制**：管理员/普通用户双角色，系统管理功能仅管理员可见，首个注册用户自动设为管理员
- **独立用户服务**：Django REST Framework 用户服务，可独立部署，支持JWT/Token双模式认证
- **像素小狗动画**：智能对话页面内置像素风格小狗，跟随鼠标移动，活动范围限制在页面内

### 技术栈

| 层级 | 技术选型 |
|------|----------|
| 后端框架 | FastAPI 0.115+ |
| 用户服务 | Django 5.0 + DRF 3.15（可独立部署） |
| 数据库 | MySQL 8.0+（SQLAlchemy ORM） |
| 向量数据库 | ChromaDB（本地持久化存储） |
| 向量嵌入 | Ollama qwen3-embedding:8b / 阿里云 text-embedding-v3 |
| 大语言模型 | Ollama qwen2.5:7b / 阿里云 qwen-plus |
| 全文检索 | 自定义 BM25 实现（jieba分词） |
| 缓存 | Redis 7.x |
| 前端 | Vue3 + Vite + Pinia + Vue Router |

---

## 环境要求

### 系统要求

- **操作系统**：Windows 10/11、macOS、Linux
- **Python**：>= 3.10
- **Node.js**：>= 18.0
- **MySQL**：8.0+
- **Redis**：7.x（可选）

### 可选依赖

- **Ollama**：本地模型服务（使用本地模型时需要）
- **阿里云 DashScope API Key**：使用云端模型时需要
- **Django User Service**：独立用户认证服务（可选，默认使用本地认证）

---

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd rag_service
```

### 2. 后端环境配置

#### 2.1 创建虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

#### 2.2 安装Python依赖

```bash
pip install -r requirements.txt
```

#### 2.3 配置环境变量

```bash
# 复制配置模板
copy .env.example .env   # Windows
cp .env.example .env     # macOS/Linux
```

编辑 `.env` 文件，配置数据库连接和其他参数：

```env
# 数据库配置
DATABASE_URL=mysql+pymysql://rag_user:RagService%402026@127.0.0.1:3306/rag_service

# JWT认证配置
JWT_SECRET_KEY=rag-secret-key-change-in-production-2026

# 认证后端（可选值: local | django）
USER_AUTH_BACKEND=local

# Django用户服务配置（USER_AUTH_BACKEND=django时使用）
DJANGO_USER_SERVICE_URL=http://127.0.0.1:8080
DJANGO_API_KEY=your-service-api-key

# 模型提供商配置（可选值: ollama | dashscope）
LLM_PROVIDER=ollama
EMBEDDING_PROVIDER=ollama

# Ollama配置
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_LLM_MODEL=qwen2.5:7b
OLLAMA_EMBEDDING_MODEL=qwen3-embedding:8b

# 阿里云DashScope配置（使用云端模型时填写）
DASHSCOPE_API_KEY=
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_LLM_MODEL=qwen-plus
DASHSCOPE_EMBEDDING_MODEL=text-embedding-v3
DASHSCOPE_EMBEDDING_DIM=1024
```

#### 2.4 初始化数据库

```bash
# 创建MySQL数据库
mysql -u root -p -e "CREATE DATABASE rag_service CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -u root -p -e "CREATE USER 'rag_user'@'localhost' IDENTIFIED BY 'RagService@2026';"
mysql -u root -p -e "GRANT ALL PRIVILEGES ON rag_service.* TO 'rag_user'@'localhost';"

# 运行数据库迁移（首次启动时自动执行）
```

#### 2.5 启动后端服务

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端服务将在 `http://localhost:8000` 启动，API文档访问 `http://localhost:8000/docs`

### 3. 前端环境配置

#### 3.1 安装Node.js依赖

```bash
cd frontend
npm install
```

#### 3.2 启动前端开发服务器

```bash
npm run dev
```

前端服务将在 `http://localhost:3000` 启动

### 4. 启动Ollama（使用本地模型时）

```bash
# 下载对话模型
ollama pull qwen2.5:7b

# 下载向量嵌入模型
ollama pull qwen3-embedding:8b

# 启动Ollama服务
ollama serve
```

### 5. 启动Django用户服务（可选）

当需要独立的用户认证服务时：

```bash
cd django_user_service

# 安装依赖
pip install -r requirements.txt

# 数据库迁移
python manage.py migrate

# 创建管理员
python manage.py create_admin --username admin --email admin@example.com --password admin123

# 启动服务
python manage.py runserver 0.0.0.0:8080
```

然后在RAG后端的 `.env` 中配置：

```env
USER_AUTH_BACKEND=django
DJANGO_USER_SERVICE_URL=http://127.0.0.1:8080
```

---

## 使用说明

### 用户注册与登录

1. 访问 `http://localhost:3000`
2. 点击"注册"创建新账号
3. 使用用户名和密码登录
4. 首个注册用户自动成为管理员

### 文档管理

1. 进入"文档管理"页面
2. 点击"上传文档"按钮，支持多选上传
3. 支持的格式：PDF、DOCX、TXT、Markdown、Excel、PPTX、CSV
4. 上传后可预览、下载或删除文档

### 知识库管理

1. 进入"知识库管理"页面
2. 创建新知识库
3. 将已上传的文档添加到知识库
4. 支持批量添加文档

### 智能对话

1. 进入"智能对话"页面
2. 在输入框中输入问题，按 Enter 发送
3. 系统会自动从知识库中检索相关文档，生成回答
4. 回答下方会显示参考来源
5. 开启"深度思考"可进行四步深度分析
6. 点击"新建对话"可清空历史开始新对话
7. 切换页面后返回自动恢复上次对话
8. 页面内置像素小狗动画，跟随鼠标移动

### 模型切换

在 `.env` 文件中修改以下配置即可切换模型：

```env
# 使用本地Ollama模型
LLM_PROVIDER=ollama
EMBEDDING_PROVIDER=ollama

# 使用阿里云DashScope模型
LLM_PROVIDER=dashscope
EMBEDDING_PROVIDER=dashscope
DASHSCOPE_API_KEY=your-api-key-here
```

支持混合模式，例如 LLM 使用云端模型，Embedding 使用本地模型：

```env
LLM_PROVIDER=dashscope
EMBEDDING_PROVIDER=ollama
```

### 认证模式切换

```env
# 使用本地认证（默认）
USER_AUTH_BACKEND=local

# 使用Django独立用户服务
USER_AUTH_BACKEND=django
DJANGO_USER_SERVICE_URL=http://127.0.0.1:8080
```

---

## 项目结构

```
rag_service/
├── backend/                    # FastAPI后端服务
│   ├── app/
│   │   ├── api/               # API路由层
│   │   │   ├── auth.py        # 认证接口
│   │   │   ├── chat.py        # 对话接口
│   │   │   ├── documents.py   # 文档管理接口
│   │   │   ├── knowledge.py   # 知识库接口
│   │   │   ├── retrieval.py   # 检索接口
│   │   │   └── users.py       # 用户管理接口
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py      # 配置管理
│   │   │   ├── database.py    # 数据库连接
│   │   │   └── security.py    # 安全认证
│   │   ├── models/            # 数据模型
│   │   ├── repositories/      # 数据访问层
│   │   ├── retrieval/         # 检索引擎
│   │   │   ├── bm25_retriever.py
│   │   │   ├── hybrid_retriever.py
│   │   │   ├── keyword_retriever.py
│   │   │   └── vector_retriever.py
│   │   ├── schemas/           # 数据校验
│   │   ├── services/          # 业务服务层
│   │   │   ├── chroma_service.py
│   │   │   ├── django_user_service.py  # Django用户服务客户端
│   │   │   ├── document_parser.py
│   │   │   ├── embedding_service.py
│   │   │   ├── llm_service.py
│   │   │   └── rag_pipeline.py
│   │   └── main.py            # 应用入口
│   ├── data/                  # 数据目录
│   │   ├── chroma/            # ChromaDB向量存储
│   │   ── uploads/           # 上传文件存储
│   ── tests/                 # 测试用例
├── frontend/                  # Vue3前端应用
│   ├── src/
│   │   ├── api/               # API请求封装
│   │   ├── components/        # 公共组件（含PixelDog像素小狗）
│   │   ├── stores/            # Pinia状态管理（auth、chat）
│   │   ├── views/             # 页面组件
│   │   └── router.js          # 路由配置
│   ── package.json
├── django_user_service/       # Django独立用户服务（可独立部署）
│   ├── django_user_service/   # 项目配置
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── users/                 # 用户应用
│   │   ├── models.py          # 用户/角色/权限/TokenExpiry模型
│   │   ├── views.py           # API视图
│   │   ├── serializers.py     # 序列化器
│   │   ├── authentication.py  # 过期Token认证 + API Key认证
│   │   ├── permissions.py     # 权限控制
│   │   └── management/commands/
│   │       ├── create_admin.py    # 创建管理员
│   │       └── cleanup_tokens.py  # 清理过期Token
│   ├── requirements.txt
│   ├── test_service.py        # 功能测试脚本
│   └── start.bat / start.sh   # 启动脚本
├── .env.example               # 环境变量模板
├── requirements.txt           # Python依赖
└── TECHNICAL_DOC.md           # 技术设计文档
```

---

## API接口

### RAG后端认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/register` | 用户注册 |
| POST | `/api/auth/login` | 用户登录 |
| POST | `/api/auth/refresh` | 刷新Token |
| POST | `/api/auth/logout` | 用户登出 |
| GET | `/api/auth/me` | 获取当前用户信息（含角色） |

### 用户管理接口（管理员）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/users/` | 用户列表（分页） |
| POST | `/api/users/` | 创建用户 |
| PUT | `/api/users/{id}` | 更新用户信息 |
| DELETE | `/api/users/{id}` | 删除用户 |

### Django用户服务接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/auth/login/` | 登录 | 否 |
| POST | `/api/auth/register/` | 注册 | 否 |
| POST | `/api/auth/logout/` | 登出 | 是 |
| POST | `/api/auth/refresh/` | 刷新Token | 是 |
| GET | `/api/users/me/` | 获取当前用户信息 | 是 |
| PUT | `/api/users/profile/` | 修改个人信息 | 是 |
| POST | `/api/users/password/` | 修改密码 | 是 |
| GET | `/api/users/` | 用户列表 | 管理员 |
| POST | `/api/users/create/` | 创建用户 | 管理员 |
| GET | `/api/users/{id}/` | 用户详情 | 管理员 |
| PUT | `/api/users/{id}/` | 编辑用户 | 管理员 |
| DELETE | `/api/users/{id}/` | 删除用户 | 管理员 |
| GET | `/api/users/login-logs/` | 登录日志 | 管理员 |

### 文档接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/documents/upload` | 上传文档 |
| GET | `/api/documents` | 获取文档列表 |
| GET | `/api/documents/{id}` | 获取文档详情 |
| GET | `/api/documents/{id}/preview` | 预览文档 |
| GET | `/api/documents/{id}/download` | 下载文档 |
| DELETE | `/api/documents/{id}` | 删除文档 |

### 知识库接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/knowledge` | 创建知识库 |
| GET | `/api/knowledge` | 获取知识库列表 |
| GET | `/api/knowledge/{id}` | 获取知识库详情 |
| POST | `/api/knowledge/{id}/documents/{doc_id}` | 添加文档到知识库 |
| GET | `/api/knowledge/{id}/documents` | 获取知识库文档列表 |
| DELETE | `/api/knowledge/{id}` | 删除知识库 |

### 对话接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/chat` | 发送对话消息（SSE流式） |
| GET | `/api/chat/sessions` | 获取会话列表 |
| GET | `/api/chat/sessions/{id}` | 获取会话详情 |
| GET | `/api/chat/sessions/{id}/messages` | 获取会话消息 |
| DELETE | `/api/chat/sessions/{id}` | 删除会话 |
| DELETE | `/api/chat/sessions` | 清除所有会话 |

### 检索接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/retrieval` | 执行混合检索 |

---

## Token过期机制

Django用户服务实现了完整的Token过期管理：

- **可配置过期时间**：通过 `AUTH_TOKEN_EXPIRY` 环境变量设置（默认86400秒=24小时）
- **自动过期检查**：每次请求自动验证Token是否过期，过期返回403
- **Token刷新**：`POST /api/auth/refresh/` 延长Token有效期
- **自动清理**：过期Token自动从数据库删除
- **定期清理**：`python manage.py cleanup_tokens` 清理历史过期记录

---

## 常见问题

### Q1: Ollama模型下载失败

**A**: 检查网络连接，确保可以访问 Ollama 模型仓库。也可以切换到阿里云 DashScope 模型：

```env
LLM_PROVIDER=dashscope
EMBEDDING_PROVIDER=dashscope
DASHSCOPE_API_KEY=your-api-key
```

### Q2: 数据库连接失败

**A**: 检查 MySQL 服务是否运行，数据库用户名密码是否正确：

```bash
# 测试数据库连接
mysql -u rag_user -p rag_service
```

### Q3: 文档上传后无法检索

**A**: 确保文档已添加到知识库中。上传文档后，需要在知识库管理页面将文档添加到指定知识库。

### Q4: 前端页面空白

**A**: 检查后端服务是否正常运行，前端代理配置是否正确。打开浏览器控制台查看是否有报错。

### Q5: 向量检索返回结果为空

**A**: 检查嵌入模型是否正常运行。如果使用 Ollama，确保 `qwen3-embedding:8b` 模型已下载并服务正在运行。

### Q6: 如何清除所有对话历史

**A**: 在"历史对话"页面点击"清除全部"按钮，或在对话页面点击"新建对话"按钮。

### Q7: Token过期如何处理

**A**: 系统会自动检测Token过期并返回403。前端应捕获该状态码，引导用户重新登录。也可在过期前调用 `POST /api/auth/refresh/` 刷新Token。

### Q8: 如何使用Django独立用户服务

**A**: 在RAG后端 `.env` 中设置 `USER_AUTH_BACKEND=django` 并配置 `DJANGO_USER_SERVICE_URL`，然后启动 `django_user_service` 项目即可。

---

## 开发指南

### 后端开发

```bash
# 运行测试
cd backend
pytest

# 代码格式化
black app/
isort app/

# 类型检查
mypy app/
```

### Django用户服务开发

```bash
cd django_user_service

# 运行功能测试
python test_service.py

# 创建管理员
python manage.py create_admin --username admin --email admin@example.com --password admin123

# 清理过期Token
python manage.py cleanup_tokens

# 数据库迁移
python manage.py makemigrations users
python manage.py migrate
```

### 前端开发

```bash
# 运行测试
cd frontend
npm run test

# 构建生产版本
npm run build

# 预览生产构建
npm run preview
```

---

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/xxx`)
3. 提交更改 (`git commit -m 'feat: add xxx'`)
4. 推送到分支 (`git push origin feature/xxx`)
5. 提交 Pull Request

### 提交规范

- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式调整
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具链相关

---

## 许可证

本项目采用 MIT 许可证。
