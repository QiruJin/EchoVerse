#!/bin/bash

# EchoVerse API 启动脚本

echo "=========================================="
echo "🎵 EchoVerse API 服务启动"
echo "=========================================="

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 错误: 未找到虚拟环境 (venv)"
    echo "请先创建虚拟环境:"
    echo "  python3 -m venv venv"
    echo "  source venv/bin/activate"
    echo "  pip install -r requirements.txt -r requirements-api.txt"
    exit 1
fi

# 激活虚拟环境
echo "📦 激活虚拟环境..."
source venv/bin/activate

# 检查依赖
echo "🔍 检查依赖..."
python -c "import fastapi" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ 错误: 未安装 FastAPI"
    echo "请安装 API 依赖:"
    echo "  pip install -r requirements-api.txt"
    exit 1
fi

# 检查 ffmpeg
echo "🔍 检查 ffmpeg..."
which ffmpeg >/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  警告: 未安装 ffmpeg"
    echo "   处理非 WAV 格式需要 ffmpeg，请安装:"
    echo "   macOS:   brew install ffmpeg"
    echo "   Ubuntu:  sudo apt-get install ffmpeg"
    echo ""
    read -p "是否继续启动? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# 启动服务
echo ""
echo "🚀 启动 API 服务..."
echo "   地址: http://localhost:8000"
echo "   文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo "=========================================="

#uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
/Users/jinqiru/Desktop/EchoVerse/venv/bin/uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000