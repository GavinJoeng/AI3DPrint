#!/bin/bash

# 生产环境启动脚本

echo "🚀 启动AI3DPrint生产环境..."

# 激活conda环境
source /opt/homebrew/anaconda3/bin/activate
conda activate ai3dprint

# 构建前端
echo "📦 构建前端项目..."
cd Frontend
npm run build

# 启动后端（包含前端静态文件）
echo "🔧 启动后端服务器 (http://127.0.0.1:5001)..."
cd ../Backend
python app.py 