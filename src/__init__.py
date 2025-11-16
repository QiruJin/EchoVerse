"""
EchoVerse - 声音风格分析与古诗文朗读系统

主要模块：
- audio_loader: 音频加载与预处理
- acoustic_features: 声学特征提取
- speaker_embedding: 说话人声纹提取
- analyzer: 核心分析接口
"""

__version__ = "0.1.0"
__author__ = "EchoVerse Team"

from .analyzer import analyze

__all__ = ["analyze"]
