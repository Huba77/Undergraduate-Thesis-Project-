#!/bin/bash

echo "========================================"
echo "8D超混沌图像加密实验"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未检测到Python3，请先安装Python 3.7+"
    echo "Ubuntu/Debian: sudo apt-get install python3"
    echo "macOS: brew install python3"
    exit 1
fi

echo "[1/3] 检查Python版本..."
python3 --version
echo ""

echo "[2/3] 安装依赖项..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[警告] 依赖安装可能出现问题，尝试继续..."
fi
echo ""

echo "[3/3] 运行实验..."
echo ""
python3 main.py "$1"
echo ""

echo "========================================"
echo "实验完成！"
echo "结果保存在 results/ 目录中"
echo "========================================"
