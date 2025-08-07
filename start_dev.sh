#!/bin/bash

# 开发环境启动脚本

echo "🚀 启动AI3DPrint开发环境..."

# 激活conda环境
source /opt/homebrew/anaconda3/bin/activate
conda activate ai3dprint

# 设置开发环境变量
export FLASK_ENV=development
export FLASK_DEBUG=1

echo "📦 启动后端服务器 (http://127.0.0.1:5001)..."
cd Backend
python app.py &
BACKEND_PID=$!

echo "🌐 启动前端开发服务器 (http://localhost:5173)..."
cd ../Frontend
npm run dev &
FRONTEND_PID=$!

echo "✅ 开发环境启动完成！"
echo "📱 前端地址: http://localhost:5173/"
echo "🔧 后端地址: http://127.0.0.1:5001/"
echo "🔗 访问后端会自动跳转到前端"

# 等待用户中断
echo "按 Ctrl+C 停止所有服务"
trap "echo '🛑 正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait 