"""创建默认测试账号 - MySQL版本"""
import sys
sys.path.insert(0, '.')

from app.core.database import init_db, create_user
from app.api.auth import hash_password
import secrets

init_db()

# 创建管理员账号
admin_id = secrets.token_urlsafe(16)
admin_hash = hash_password("admin123")
result = create_user(admin_id, "admin", "admin@rag.local", admin_hash, "admin")
if result:
    print("管理员账号创建成功: admin / admin123")
else:
    print("管理员账号已存在")

# 创建普通用户
user_id = secrets.token_urlsafe(16)
user_hash = hash_password("user123")
result = create_user(user_id, "user", "user@rag.local", user_hash, "user")
if result:
    print("普通用户创建成功: user / user123")
else:
    print("普通用户已存在")
