# Django User Service

独立的Django REST Framework用户服务，为RAG对话系统提供用户认证、授权和管理功能。

## 快速开始

```bash
# 1. 进入项目目录
cd django_user_service

# 2. 配置环境变量
copy .env.example .env

# 3. 安装依赖
pip install -r requirements.txt

# 4. 数据库迁移
python manage.py migrate

# 5. 创建管理员
python manage.py create_admin --username admin --email admin@example.com --password admin123

# 6. 启动服务 (默认端口8080)
python manage.py runserver 0.0.0.0:8080
```

## API接口

### 认证接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| POST | `/api/auth/login/` | 登录 | 否 |
| POST | `/api/auth/register/` | 注册 | 否 |
| POST | `/api/auth/logout/` | 登出 | 是 |

### 用户接口

| 方法 | 路径 | 说明 | 认证 |
|------|------|------|------|
| GET | `/api/users/me/` | 获取当前用户信息 | 是 |
| PUT | `/api/users/profile/` | 修改个人信息 | 是 |
| POST | `/api/users/password/` | 修改密码 | 是 |
| GET | `/api/users/` | 用户列表 | 管理员 |
| POST | `/api/users/create/` | 创建用户 | 管理员 |
| GET | `/api/users/{id}/` | 用户详情 | 管理员 |
| PUT | `/api/users/{id}/` | 编辑用户 | 管理员 |
| DELETE | `/api/users/{id}/` | 删除用户 | 管理员 |
| GET | `/api/users/login-logs/` | 登录日志 | 管理员 |

## 与RAG系统集成

在RAG系统的 `.env` 中配置：

```env
USER_AUTH_BACKEND=django
DJANGO_USER_SERVICE_URL=http://127.0.0.1:8080
DJANGO_API_KEY=your-api-key
```

## 管理后台

访问 `http://127.0.0.1:8080/admin/` 使用管理员账号登录。
