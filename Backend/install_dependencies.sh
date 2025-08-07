#!/bin/bash

echo "=== AI3DPrint 后端依赖安装脚本 ==="
echo ""

# 检查Python版本
echo "检查Python版本..."
python --version
if [ $? -ne 0 ]; then
    echo "错误: Python未安装或不在PATH中"
    exit 1
fi

# 检查pip
echo "检查pip..."
pip --version
if [ $? -ne 0 ]; then
    echo "错误: pip未安装"
    exit 1
fi

# 升级pip
echo "升级pip..."
pip install --upgrade pip

# 安装依赖
echo "安装Python依赖..."
pip install -r requirements.txt

# 检查安装结果
echo ""
echo "=== 安装完成 ==="
echo "检查关键依赖..."

# 检查Flask
python -c "import flask; print(f'Flask版本: {flask.__version__}')"

# 检查SQLAlchemy
python -c "import sqlalchemy; print(f'SQLAlchemy版本: {sqlalchemy.__version__}')"

# 检查PyMySQL
python -c "import pymysql; print(f'PyMySQL版本: {pymysql.__version__}')"

# 检查requests
python -c "import requests; print(f'requests版本: {requests.__version__}')"

# 检查trimesh
python -c "import trimesh; print(f'trimesh版本: {trimesh.__version__}')"

echo ""
echo "所有依赖安装完成！"
echo "现在您可以运行: python app.py" 