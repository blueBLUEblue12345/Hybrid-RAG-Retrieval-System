#!/bin/bash
# Django User Service 启动脚本
# 使用方式: ./start.sh [port]
# 默认端口: 8080

PORT=${1:-8080}

echo "============================================"
echo "  Django User Service 启动中..."
echo "  端口: $PORT"
echo "============================================"

# 检查虚拟环境
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# 安装依赖
pip install -r requirements.txt -q

# 数据库迁移
python manage.py migrate --run-syncdb

echo ""
echo "启动服务: http://127.0.0.1:$PORT"
echo ""

python manage.py runserver 0.0.0.0:$PORT
