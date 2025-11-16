#!/bin/bash
# EchoVerse 环境配置脚本

set -e  # 遇到错误立即退出

echo "🎵 EchoVerse 环境初始化"
echo "================================"

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装 Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2 | cut -d '.' -f 1,2)
echo "✅ 检测到 Python $PYTHON_VERSION"

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    echo "✅ 虚拟环境创建成功"
else
    echo "⚠️  虚拟环境已存在，跳过创建"
fi

# 激活虚拟环境
echo "🔄 激活虚拟环境..."
source venv/bin/activate

# 升级 pip
echo "⬆️  升级 pip..."
pip install --upgrade pip

# 安装依赖
echo "📥 安装项目依赖..."
pip install -r requirements.txt

# 创建必要的目录
mkdir -p tests/test_audio
mkdir -p models
mkdir -p logs

# 创建测试音频占位文件
touch tests/test_audio/.gitkeep

echo ""
echo "================================"
echo "✅ 环境配置完成！"
echo ""
echo "下一步："
echo "1. 激活虚拟环境: source venv/bin/activate"
echo "2. 运行测试: python examples/basic_analysis.py"
echo ""
echo "🎉 开始你的 EchoVerse 之旅吧！"
