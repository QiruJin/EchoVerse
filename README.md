# EchoVerse - 声音风格分析与古诗文朗读系统

> 让每个人都能用自己或他人的声音与说话风格，朗读并理解古诗文

## 项目愿景

EchoVerse 旨在创建一个创新的古诗文学习平台，通过：
- **声音克隆**：提取并复现用户或他人的声音特征
- **风格迁移**：保留说话风格（语速、韵律、情感）
- **智能陪伴**：使用 LLM 提供深度讲解与互动式解读

## 当前阶段：Phase 2 - Backend API ✨

### ✅ Phase 1 已完成
- `analyze(audio_path)` 函数：提取声学特征、声纹嵌入
- 支持多种音频格式（WAV, MP3, FLAC, OGG, M4A, AAC, MP4）
- 完整的风格分析与摘要

### 🆕 Phase 2 新增功能
- **FastAPI 后端服务**：RESTful API 接口
- **文件上传**：支持通过 HTTP 上传音频文件
- **自动格式转换**：所有格式统一转换为 WAV 处理
- **完整文档**：Swagger UI、ReDoc 自动生成
- **错误处理**：统一的错误响应格式
- **CORS 支持**：跨域资源共享配置

### 技术栈
- **音频处理**：librosa, soundfile, ffmpeg
- **深度学习**：PyTorch 2.0+
- **Speaker Embedding**：SpeechBrain ECAPA-TDNN (192维)
- **API 框架**：FastAPI + Uvicorn
- **配置管理**：Pydantic Settings

✅ **完美支持 Apple Silicon (M1/M2/M3)**

## 快速开始

### 方式一：使用 API 服务（推荐）

#### 1. 安装依赖
```bash
# 创建独立虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装核心依赖 + API 依赖
pip install -r requirements.txt -r requirements-api.txt
```

#### 2. 启动 API 服务
```bash
# 开发模式（自动重载）
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式（多进程）
uvicorn src.api.main:app --workers 4 --host 0.0.0.0 --port 8000
```

#### 3. 访问 API 文档
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

#### 4. 使用 API

**curl 示例**:
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@sample.wav" \
  -F "include_embedding=true"
```

**Python 示例**:
```python
import requests

files = {'file': open('sample.wav', 'rb')}
data = {'include_embedding': True}

response = requests.post(
    'http://localhost:8000/api/v1/analyze',
    files=files,
    data=data
)

result = response.json()
print(result['data']['style_summary']['overall'])
```

**查看详细 API 文档**: [docs/API_GUIDE.md](docs/API_GUIDE.md)

---

### 方式二：直接使用 Python 函数

#### 1. 安装依赖
```bash
pip install -r requirements.txt
```

#### 2. 基础使用
```python
from src.analyzer import analyze
import json

# 分析音频（支持 wav, mp3, flac, ogg, m4a, aac, mp4）
result = analyze("your_audio.wav")

# 查看结果
print(json.dumps(result, ensure_ascii=False, indent=2))
```

#### 3. 命令行示例
```bash
python examples/basic_analysis.py sample.wav
python examples/basic_analysis.py sample.wav --no-embedding  # 跳过声纹
python examples/basic_analysis.py sample.wav --output result.json  # 保存结果
```

**查看详细使用指南**: [QUICKSTART.md](QUICKSTART.md)

**无需任何 Token 配置！**SpeechBrain 模型会自动下载。

## 项目结构
```
EchoVerse/
├── src/                     # 核心源代码
│   ├── audio_loader.py      # 音频加载与预处理
│   ├── acoustic_features.py # 声学特征提取
│   ├── speaker_embedding.py # 说话人嵌入
│   ├── analyzer.py          # 主分析函数
│   └── api/                 # 🆕 FastAPI 后端
│       ├── main.py          #     应用主入口
│       ├── routes.py        #     API 路由
│       ├── models.py        #     数据模型
│       └── config.py        #     配置管理
├── tests/                   # 测试文件
│   ├── test_api.py          # 🆕 API 测试脚本
│   ├── verify_models.py     # 🆕 模型验证脚本
│   └── test_audio/          #     测试音频文件
├── examples/                # 使用示例
│   └── basic_analysis.py    #     基础分析示例
├── docs/                    # 📚 文档
│   ├── API_GUIDE.md         # 🆕 API 使用指南
│   ├── MIGRATION.md         #     迁移记录
│   └── DEVELOPMENT.md       #     开发日志
├── uploads/                 # 🆕 临时上传目录
├── requirements.txt         # 核心依赖
├── requirements-api.txt     # 🆕 API 依赖
├── QUICKSTART.md            # 快速开始指南
├── README.md                # 项目主文档
├── setup.sh                 # 项目初始化脚本
├── start_api.sh             # 🆕 API 启动脚本
└── .env.example             # 🆕 环境变量模板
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

- [x] **Phase 1**：音频分析脚本 ✅
  - [x] 音频加载与格式转换
  - [x] 声学特征提取
  - [x] 说话人嵌入（SpeechBrain ECAPA-TDNN）
  - [x] 风格摘要生成

- [x] **Phase 2**：Backend API 服务 ✅（当前）
  - [x] FastAPI RESTful API
  - [x] 文件上传处理
  - [x] 自动文档生成（Swagger/ReDoc）
  - [x] 错误处理与日志
  - [x] CORS 配置

- [ ] **Phase 3**：前端界面
  - [ ] 音频文件上传
  - [ ] 实时录音功能
  - [ ] 分析结果可视化
  - [ ] 声纹对比工具

- [ ] **Phase 4**：声音克隆与 TTS
  - [ ] TTS 模型集成
  - [ ] 声音克隆训练
  - [ ] 风格迁移

- [ ] **Phase 5**：LLM 古诗文讲解
  - [ ] 古诗文数据库
  - [ ] LLM 集成（讲解与陪伴）
  - [ ] 用户交互界面

## 文档

- **[docs/API_GUIDE.md](docs/API_GUIDE.md)** - 🆕 API 使用指南
- **[QUICKSTART.md](QUICKSTART.md)** - 快速开始指南
- **[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)** - 开发日志和技术决策
- **[docs/MIGRATION.md](docs/MIGRATION.md)** - 迁移记录（pyannote → SpeechBrain）

## 贡献指南
查看 [DEVELOPMENT.md](docs/DEVELOPMENT.md) 了解开发细节和决策记录。

## License
MIT License

---
*"让古诗文在你的声音中重生"*
