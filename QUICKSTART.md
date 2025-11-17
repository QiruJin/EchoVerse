# 🚀 快速开始指南

## 环境安装（首次使用）

### 方式一：自动脚本（推荐）

```bash
# 在 EchoVerse 目录下运行
./setup.sh
```

### 方式二：手动安装

```bash
# 1. 创建虚拟环境
python3 -m venv venv

# 2. 激活虚拟环境
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate     # Windows

# 3. 升级 pip
pip install --upgrade pip

# 4. 安装依赖
pip install -r requirements.txt
```

⚠️ **重要提示**：
- 首次运行会自动下载 Speaker Embedding 模型（约 40MB）
- 需要稳定的网络连接
- 如果不需要声纹特征，可以跳过嵌入提取（`--no-embedding`）
- ✅ **完美支持 Apple Silicon (M1/M2/M3)**：无需任何特殊配置
- ✅ **无需 Token**：使用 SpeechBrain，自动下载模型

---

## 准备测试音频

将你的音频文件放到 `tests/test_audio/` 目录，或使用任意路径的音频文件。

支持格式：`wav`, `mp3`, `flac`, `ogg`, `m4a`, `aac`, `mp4`

---

## 运行分析

### 1. 基础分析（完整功能）

```bash
python examples/basic_analysis.py your_audio.wav
```

**示例输出**：
```
🎵 EchoVerse 音频分析
============================================================
文件: sample.wav

[1/4] 读取音频信息...
  ✅ 时长: 5.20秒
  ✅ 采样率: 44100 Hz

[2/4] 加载音频数据...
  ✅ 加载成功: 83200 采样点

[3/4] 提取声学特征...
  ✅ 音高: 180.5 Hz
  ✅ 语速: 4.2 音节/秒
  ✅ 停顿: 3 处

[4/4] 提取说话人嵌入...
  ✅ 嵌入维度: 512
  ✅ 向量范数: 12.3456

============================================================
✅ 分析完成! 耗时: 8.52 秒
📊 风格摘要: 音调适中，语速中等，节奏适中，表达力丰富
============================================================
```

### 2. 快速分析（跳过嵌入，节省时间）

如果只需要声学特征，不需要声纹：

```bash
python examples/basic_analysis.py your_audio.wav --no-embedding
```

### 3. 保存结果到JSON

```bash
python examples/basic_analysis.py your_audio.wav --output result.json
```

### 4. 查看完整详情

```bash
python examples/basic_analysis.py your_audio.wav --verbose
```

---

## 在代码中使用

```python
from src.analyzer import analyze
import json

# 分析音频
result = analyze("your_audio.wav")

# 查看结果
print(json.dumps(result, ensure_ascii=False, indent=2))

# 访问特定信息
print(f"音高: {result['acoustic_features']['pitch']['mean']} Hz")
print(f"语速: {result['acoustic_features']['speaking_rate']['syllables_per_second']} 音节/秒")
print(f"风格: {result['style_summary']['overall']}")

# 声纹向量（用于声音克隆）
embedding = result['speaker_embedding']['embedding']
```

---

## 输出JSON结构

```json
{
  "success": true,
  "audio_info": {
    "file_name": "sample.wav",
    "duration": 5.2,
    "sample_rate": 16000,
    "channels": 1,
    "format": "WAV"
  },
  "acoustic_features": {
    "pitch": {
      "mean": 180.5,
      "std": 25.3,
      "min": 120.2,
      "max": 245.8,
      "range": 125.6,
      "median": 178.9,
      "voiced_ratio": 0.82
    },
    "energy": {
      "mean_rms": 0.15,
      "std_rms": 0.08,
      "mean_db": -12.5,
      "std_db": 5.2,
      "dynamic_range_db": 18.3
    },
    "pauses": {
      "num_pauses": 3,
      "total_pause_duration": 1.2,
      "pause_ratio": 0.23,
      "avg_pause_duration": 0.4,
      "speech_segments": 4
    },
    "speaking_rate": {
      "syllables_per_second": 4.2,
      "syllables_per_second_speech": 5.5,
      "total_syllables": 22,
      "articulation_rate": 5.5
    },
    "mfcc": { ... },
    "prosody": {
      "pitch_style": "适中",
      "energy_style": "音量适中",
      "pause_style": "节奏适中",
      "expressiveness": "丰富"
    }
  },
  "speaker_embedding": {
    "embedding": [0.123, -0.456, ...],  // 192维向量
    "dimension": 192,
    "norm": 12.3456
  },
  "style_summary": {
    "pitch_description": "适中",
    "rate_description": "中等",
    "expressiveness": "丰富",
    "rhythm": "节奏适中",
    "overall": "音调适中，语速中等，节奏适中，表达力丰富"
  },
  "metadata": {
    "analysis_time": 8.52,
    "model_version": "0.1.0",
    "embedding_model": "speechbrain/spkrec-ecapa-voxceleb"
  }
}
```

---

## 常见问题

### Q: 模型下载慢或失败？

**A**: 国内用户可以配置 Hugging Face 镜像：
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

### Q: 我不需要声纹特征，能跳过吗？

**A**: 可以！使用 `--no-embedding` 跳过（快 5-10 倍）：
```bash
python examples/basic_analysis.py your_audio.wav --no-embedding
```

### Q: 分析速度慢？

**A**:
- 使用 `--no-embedding` 可以快5-10倍
- 首次运行会下载模型，之后会快很多
- 音频文件越长，分析越慢（正常现象）

### Q: 支持中文语音吗？

**A**: 是的！声学特征提取不限语言。说话人嵌入模型在多语言数据集上训练，支持中文。

### Q: 在 Apple Silicon (M1/M2/M3) Mac 上能用吗？

**A**: 完全支持！使用 SpeechBrain ECAPA-TDNN，原生支持 Apple Silicon。
甚至可以使用 MPS (Apple GPU) 加速，性能优秀。

### Q: 可以批量处理吗？

**A**: 当前版本是单文件处理。批量处理脚本在开发中（Phase 2）。

---

## 下一步

✅ 恭喜！你已经完成了 **Phase 1: MVP 核心功能**

接下来可以：
1. 查看 `DEVELOPMENT.md` 了解技术细节
2. 等待 **Phase 2**：将脚本包装成 Web API 服务
3. 等待 **Phase 3**：前端上传/录音界面

---

---

## ⚙️ 音频格式自动转换

EchoVerse 自动将所有非 WAV 格式转换为标准 WAV，确保兼容性和处理质量。

### 处理流程

```
任何格式 → ffmpeg 转换 → 临时 WAV (16kHz, 单声道) → 分析 → 自动清理
```

**统一转换策略**：
- ✅ **音频加载器**：转换为 WAV → 提取波形数据
- ✅ **声学特征提取**：使用转换后的波形数据
- ✅ **声纹嵌入提取**：转换为 WAV → 提取嵌入向量
- 🎯 **保证一致性**：所有模块使用相同的音频数据（16kHz 单声道 WAV）

### 支持的格式

| 格式 | 类型 | 处理方式 |
|------|------|----------|
| WAV | 音频 | ✅ 直接加载（最快） |
| MP3 | 音频 | 🔄 转换为 WAV |
| FLAC | 音频 | 🔄 转换为 WAV |
| AAC | 音频 | 🔄 转换为 WAV |
| M4A | 音频 | 🔄 转换为 WAV |
| OGG | 音频 | 🔄 转换为 WAV |
| MP4 | 视频 | 🔄 提取音频 → WAV |

### 安装 ffmpeg（必须）

处理非 WAV 格式需要 ffmpeg：

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg

# Windows
# 从 https://ffmpeg.org/download.html 下载安装

# 验证安装
ffmpeg -version
```

### 使用示例

```bash
# 分析任何格式（自动转换）
python examples/basic_analysis.py audio.mp3
python examples/basic_analysis.py video.mp4
python examples/basic_analysis.py music.flac

# 输出示例：
#   🎵 检测到 .MP3 格式，转换为 WAV...
#   ✅ 转换成功
#   [继续正常分析流程...]
```

### 优势

- ✅ **统一处理**：所有格式标准化为 WAV
- ✅ **兼容性好**：避免各种格式的兼容性问题
- ✅ **质量保证**：16kHz 采样率，单声道，统一标准
- ✅ **自动清理**：临时文件使用后自动删除
- ✅ **用户友好**：无需手动转换，直接丢任何格式

---

## 🎯 Speaker Embedding 技术说明

EchoVerse 使用 **SpeechBrain ECAPA-TDNN** 模型：

- **模型**: Emphasized Channel Attention, Propagation and Aggregation TDNN
- **训练数据**: VoxCeleb1 & VoxCeleb2
- **性能**: EER 0.69% on VoxCeleb1-test（优于大多数系统）
- **嵌入维度**: 192 维
- **优势**:
  - ✅ 完美支持 Apple Silicon (包括 MPS GPU)
  - ✅ 无需任何 Token 或认证
  - ✅ 模型体积小（约 40MB）
  - ✅ 推理速度快

---

需要帮助？查看 `README.md` 或提交 Issue。
