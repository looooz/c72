#!/bin/bash

echo "🎮 怀旧电子宠物 - 启动脚本 🎮"
echo "====================================="

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$BASE_DIR/backend"
FRONTEND_DIR="$BASE_DIR/frontend"

check_python() {
    if ! command -v python3 &> /dev/null; then
        echo "❌ 错误：未找到 Python3，请先安装 Python 3"
        exit 1
    fi
    echo "✅ Python3: $(python3 --version)"
}

check_node() {
    if ! command -v node &> /dev/null; then
        echo "❌ 错误：未找到 Node.js，请先安装 Node.js"
        exit 1
    fi
    echo "✅ Node.js: $(node --version)"
}

install_backend() {
    echo "📦 检查后端依赖..."
    cd "$BACKEND_DIR"
    if [ ! -d "venv" ]; then
        echo "  创建虚拟环境..."
        python3 -m venv venv
    fi
    source venv/bin/activate
    pip install -q -r requirements.txt
    echo "✅ 后端依赖安装完成"
}

install_frontend() {
    echo "📦 检查前端依赖..."
    cd "$FRONTEND_DIR"
    if [ ! -d "node_modules" ]; then
        echo "  安装 npm 依赖..."
        npm install --silent
    fi
    echo "✅ 前端依赖安装完成"
}

start_backend() {
    cd "$BACKEND_DIR"
    source venv/bin/activate
    echo "🚀 启动后端服务 (端口 5001)..."
    python3 app.py &
    BACKEND_PID=$!
    echo "  后端 PID: $BACKEND_PID"
}

start_frontend() {
    cd "$FRONTEND_DIR"
    echo "🚀 启动前端服务 (端口 3001)..."
    npm run dev &
    FRONTEND_PID=$!
    echo "  前端 PID: $FRONTEND_PID"
}

cleanup() {
    echo ""
    echo "🛑 正在停止服务..."
    if [ -n "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        echo "  后端服务已停止"
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        echo "  前端服务已停止"
    fi
    # 杀掉可能残留的子进程
    pkill -f "python3 app.py" 2>/dev/null
    pkill -f "vite" 2>/dev/null
    echo "✅ 所有服务已停止"
    exit 0
}

trap cleanup SIGINT SIGTERM

check_python
check_node
install_backend
install_frontend

echo ""
echo "====================================="
echo "🚀 正在启动所有服务..."
echo "====================================="

start_backend
sleep 2
start_frontend

echo ""
echo "====================================="
echo "✅ 所有服务已启动！"
echo ""
echo "🌐 前端地址: http://localhost:3001"
echo "🔧 后端地址: http://localhost:5001"
echo ""
echo "按 Ctrl+C 停止所有服务"
echo "====================================="

wait
