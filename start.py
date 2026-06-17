import subprocess
import sys
import os
import time
import signal

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

def check_env():
    try:
        subprocess.run(["python", "--version"], check=True, capture_output=True)
    except FileNotFoundError:
        print("[错误] 未检测到 Python，请先安装 Python 3.12+")
        sys.exit(1)
    try:
        subprocess.run(["node", "--version"], check=True, capture_output=True)
    except FileNotFoundError:
        print("[错误] 未检测到 Node.js，请先安装 Node.js 18+")
        sys.exit(1)

def start_backend():
    print("[1/2] 正在启动后端服务...")
    cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "18000"]
    proc = subprocess.Popen(cmd, cwd=BACKEND_DIR, creationflags=subprocess.CREATE_NEW_CONSOLE)
    return proc

def start_frontend():
    print("[2/2] 正在启动前端服务...")
    npm = "npm.cmd" if sys.platform == "win32" else "npm"
    proc = subprocess.Popen([npm, "run", "dev"], cwd=FRONTEND_DIR, creationflags=subprocess.CREATE_NEW_CONSOLE)
    return proc

def main():
    print("=" * 44)
    print("       RAG 对话系统 一键启动")
    print("=" * 44)
    print()

    check_env()

    backend_proc = start_backend()
    time.sleep(3)
    frontend_proc = start_frontend()

    print()
    print("=" * 44)
    print("  后端: http://localhost:8000")
    print("  前端: http://localhost:3000")
    print("  按 Ctrl+C 停止所有服务")
    print("=" * 44)

    try:
        backend_proc.wait()
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        backend_proc.terminate()
        frontend_proc.terminate()
        print("服务已停止。")

if __name__ == "__main__":
    main()
