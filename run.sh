#!/bin/bash

echo "========================================"
echo "  劳动合同审查服务启动脚本"
echo "========================================"
echo ""

echo "[1/3] 检查 Python 环境..."
python3 --version
if [ $? -ne 0 ]; then
    echo "错误: 未找到 Python，请先安装 Python 3.8+"
    exit 1
fi

echo ""
echo "[2/3] 安装依赖..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "警告: 依赖安装可能存在问题，请手动检查"
fi

echo ""
echo "[3/3] 启动服务..."
echo ""
echo "服务将在 http://localhost:5000 启动"
echo "健康检查: http://localhost:5000/api/health"
echo "API 文档: POST http://localhost:5000/api/review"
echo ""
echo "按 Ctrl+C 停止服务"
echo "========================================"
echo ""

python3 app.py
