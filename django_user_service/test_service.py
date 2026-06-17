"""Django User Service 功能测试脚本"""
import requests
import os
import sys

# 添加Django项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'django_user_service'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_user_service.settings')

import django
django.setup()

from django.utils import timezone
from users.models import TokenExpiry

BASE = 'http://127.0.0.1:8080'
passed = 0
failed = 0


def test(name, method, url, data=None, headers=None, expect=200):
    global passed, failed
    methods = {
        'get': requests.get,
        'post': requests.post,
        'put': requests.put,
        'delete': requests.delete
    }
    r = methods[method](url, json=data, headers=headers)
    status = 'PASS' if r.status_code == expect else 'FAIL'
    if status == 'PASS':
        passed += 1
    else:
        failed += 1
    print(f'[{status}] {name} -> {r.status_code} (expect {expect})')
    if status == 'FAIL':
        print(f'  Response: {r.text[:200]}')
    return r


print('=' * 60)
print('Django User Service 功能测试')
print('=' * 60)

# 1. 注册新用户
r = test('注册新用户', 'post', f'{BASE}/api/auth/register/', {
    'username': 'testuser1',
    'email': 'test1@example.com',
    'password': 'test123456',
    'password_confirm': 'test123456'
}, expect=201)
token1 = r.json().get('token', '')

# 2. 注册重复用户
test('注册重复用户', 'post', f'{BASE}/api/auth/register/', {
    'username': 'testuser1',
    'email': 'test1@example.com',
    'password': 'test123456',
    'password_confirm': 'test123456'
}, expect=400)

# 3. 注册密码不一致
test('注册密码不一致', 'post', f'{BASE}/api/auth/register/', {
    'username': 'testuser2',
    'email': 'test2@example.com',
    'password': 'test123456',
    'password_confirm': 'wrong'
}, expect=400)

# 4. 登录
r = test('登录', 'post', f'{BASE}/api/auth/login/', {
    'username': 'admin',
    'password': 'admin123'
})
admin_token = r.json().get('token', '')
expires_in = r.json().get('expires_in', 0)
print(f'  Token过期时间: {expires_in}s')

# 5. 登录失败
test('登录-错误密码', 'post', f'{BASE}/api/auth/login/', {
    'username': 'admin',
    'password': 'wrong'
}, expect=401)

# 6. 登录-不存在的用户
test('登录-不存在的用户', 'post', f'{BASE}/api/auth/login/', {
    'username': 'nobody',
    'password': 'wrong'
}, expect=401)

# 7. 获取当前用户信息
test('获取当前用户信息', 'get', f'{BASE}/api/users/me/',
     headers={'Authorization': f'Token {admin_token}'})

# 8. 无Token访问
test('无Token访问', 'get', f'{BASE}/api/users/me/', expect=403)

# 9. 无效Token访问
test('无效Token访问', 'get', f'{BASE}/api/users/me/',
     headers={'Authorization': 'Token invalidtoken123'}, expect=403)

# 10. 修改个人信息
test('修改个人信息', 'put', f'{BASE}/api/users/profile/',
     {'phone': '13800138000', 'avatar': 'https://example.com/avatar.png'},
     headers={'Authorization': f'Token {admin_token}'})

# 11. 刷新Token
r = test('刷新Token', 'post', f'{BASE}/api/auth/refresh/',
         headers={'Authorization': f'Token {admin_token}'})
new_expires = r.json().get('expires_in')
print(f'  新过期时间: {new_expires}s')

# 12. 用户列表(管理员)
test('用户列表', 'get', f'{BASE}/api/users/',
     headers={'Authorization': f'Token {admin_token}'})

# 13. 用户列表(普通用户-无权限)
test('用户列表-无权限', 'get', f'{BASE}/api/users/',
     headers={'Authorization': f'Token {token1}'}, expect=403)

# 14. 管理员创建用户
test('管理员创建用户', 'post', f'{BASE}/api/users/create/',
     {'username': 'newuser', 'email': 'new@example.com', 'password': 'pass123456', 'role': 'user'},
     headers={'Authorization': f'Token {admin_token}'}, expect=201)

# 15. 修改密码
test('修改密码', 'post', f'{BASE}/api/users/password/',
     {'old_password': 'admin123', 'new_password': 'admin456', 'new_password_confirm': 'admin456'},
     headers={'Authorization': f'Token {admin_token}'})

# 16. 用新密码登录
r = test('新密码登录', 'post', f'{BASE}/api/auth/login/', {
    'username': 'admin',
    'password': 'admin456'
})
admin_token = r.json().get('token', '')

# 17. 登录日志
test('登录日志', 'get', f'{BASE}/api/users/login-logs/',
     headers={'Authorization': f'Token {admin_token}'})

# 18. Token过期测试
TokenExpiry.objects.filter(token_key=admin_token).update(
    expires_at=timezone.now() - timezone.timedelta(hours=1)
)
test('过期Token访问', 'get', f'{BASE}/api/users/me/',
     headers={'Authorization': f'Token {admin_token}'}, expect=403)

# 19. 登出
r = test('重新登录', 'post', f'{BASE}/api/auth/login/', {
    'username': 'admin',
    'password': 'admin456'
})
admin_token = r.json().get('token', '')
test('登出', 'post', f'{BASE}/api/auth/logout/',
     headers={'Authorization': f'Token {admin_token}'})

# 20. 登出后使用Token
test('登出后使用Token', 'get', f'{BASE}/api/users/me/',
     headers={'Authorization': f'Token {admin_token}'}, expect=403)

print()
print('=' * 60)
print(f'测试完成: {passed} 通过, {failed} 失败')
print('=' * 60)
