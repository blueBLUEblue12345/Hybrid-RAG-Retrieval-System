@echo off
REM Django User Service 启动脚本
REM 使用方式: start.bat [port]
REM 默认端口: 8080

SET PORT=%1
IF "%PORT%"=="" SET PORT=8080

echo ============================================
echo   Django User Service 启动中...
echo   端口: %PORT%
echo ============================================

REM 检查虚拟环境
IF EXIST "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
)

REM 安装依赖
pip install -r requirements.txt -q

REM 数据库迁移
python manage.py migrate --run-syncdb

echo.
echo 启动服务: http://127.0.0.1:%PORT%
echo.

python manage.py runserver 0.0.0.0:%PORT%
