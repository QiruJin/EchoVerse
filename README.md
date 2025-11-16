# EchoVerse - 声音风格分析与古诗文朗读系统

> 让每个人都能用自己或他人的声音与说话风格，朗读并理解古诗文

## 项目愿景

EchoVerse 旨在创建一个创新的古诗文学习平台，通过：
- **声音克隆**：提取并复现用户或他人的声音特征
- **风格迁移**：保留说话风格（语速、韵律、情感）
- **智能陪伴**：使用 LLM 提供深度讲解与互动式解读

## 当前阶段：MVP Phase 1

### 核心功能
实现 `analyze(audio_path)` 函数，从音频中提取：
- **声学特征**：音高、语速、能量、停顿模式、音色
- **声纹特征**：Speaker Embedding（128/512维向量）
- **风格摘要**：说话风格的结构化描述

### 技术栈
- **音频处理**：librosa, soundfile
- **深度学习**：PyTorch 2.0+
- **Speaker Embedding**：SpeechBrain ECAPA-TDNN
- **API框架**（下阶段）：FastAPI

✅ **完美支持 Apple Silicon (M1/M2/M3)**

## 快速开始

### 1. 环境配置
```bash
# 创建独立虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

**无需任何 Token 配置！**SpeechBrain 模型会自动下载。

### 2. 基础使用
```python
from src.analyzer import analyze
import json

# 分析音频（支持 wav, mp3, flac, ogg, m4a, aac, mp4）
result = analyze("your_audio.wav")

# 查看结果
print(json.dumps(result, ensure_ascii=False, indent=2))
```

### 3. 运行示例
```bash
python examples/basic_analysis.py --audio tests/test_audio/sample.wav
```

## 项目结构
```
EchoVerse/
├── src/                     # 核心源代码
│   ├── audio_loader.py      # 音频加载与预处理
│   ├── acoustic_features.py # 声学特征提取
│   ├── speaker_embedding.py # 说话人嵌入
│   └── analyzer.py          # 主分析函数
├── tests/                   # 测试文件
├── examples/                # 使用示例
├── docs/                    # 文档
│   └── DEVELOPMENT.md       # 开发日志
└── requirements.txt         # Python依赖
```

## 输出示例
```json
{
  "audio_info": {
    "duration": 5.2,
    "sample_rate": 16000,
    "channels": 1
  },
  "acoustic_features": {
    "pitch": {
      "mean": 180.5,
      "std": 25.3,
      "range": [120.2, 245.8]
    },
    "speaking_rate": 4.5,
    "energy": {...},
    "pauses": {...}
  },
  "speaker_embedding": [0.123, -0.456, ...],
  "style_summary": {
    "tone": "平稳",
    "rhythm": "中速",
    "expressiveness": "适中"
  }
}
```

## 开发路线图

- [x] **Phase 1**：音频分析脚本（当前）
- [ ] **Phase 2**：服务化（FastAPI + 文件上传）
- [ ] **Phase 3**：前端界面（上传/录音）
- [ ] **Phase 4**：声音克隆与TTS集成
- [ ] **Phase 5**：LLM 古诗文讲解系统

## 文档

- **[QUICKSTART.md](QUICKSTART.md)** - 快速开始指南
- **[DEVELOPMENT.md](docs/DEVELOPMENT.md)** - 开发日志和技术决策

## 贡献指南
查看 [DEVELOPMENT.md](docs/DEVELOPMENT.md) 了解开发细节和决策记录。

## License
MIT License

---
*"让古诗文在你的声音中重生"*
