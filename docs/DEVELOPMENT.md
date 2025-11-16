# EchoVerse 开发日志

> 记录开发过程中的关键决策、技术选型、遇到的问题及解决方案

## 项目初始化 - 2025-11-15

### 项目背景
创建一个声音风格分析与古诗文朗读系统，MVP目标：
- 输入：用户音频
- 输出：结构化的声音特征JSON（声学特征 + 声纹）

### 技术选型决策

#### 1. 音频处理库
**选择**：librosa + soundfile
- **理由**：
  - librosa：功能全面，社区活跃，适合特征提取
  - soundfile：快速音频I/O，支持多种格式
- **替代方案**：
  - torchaudio（与PyTorch生态更统一，但对于初期特征提取librosa更方便）

#### 2. Speaker Embedding 模型
**初选**：pyannote.audio
- **优点**：
  - 预训练模型质量高
  - 直接输出标准化的 embedding
  - 活跃维护
- **备选**：
  - SpeechBrain (spkrec-ecapa-voxceleb)：性能更好，但配置稍复杂
  - 自训练 x-vector：完全可控，但需要大量数据

#### 3. 深度学习框架
**选择**：PyTorch
- **理由**：pyannote.audio 依赖，生态成熟

#### 4. API框架（Phase 2）
**预选**：FastAPI
- **理由**：异步、快速、自动文档生成、类型提示友好

### 项目结构设计
```
src/          # 模块化设计，单一职责
├── audio_loader.py      # 音频加载与标准化
├── acoustic_features.py # 声学特征提取（pitch, energy, rate等）
├── speaker_embedding.py # 声纹特征提取
└── analyzer.py          # 整合模块，对外接口
```

### 环境隔离策略
- 使用独立 `venv` 避免与系统Python冲突
- `requirements.txt` 锁定版本，确保可复现性

---

## Phase 1: 核心分析脚本

### 2025-11-15 - 环境搭建

#### 依赖规划
- **音频处理**：librosa, soundfile, numpy
- **深度学习**：torch, pyannote.audio
- **工具**：scikit-learn（可能用于特征归一化）

#### 实现步骤
1. ✅ 创建项目结构
2. ✅ 编写 README.md
3. ✅ 创建 DEVELOPMENT.md
4. ⏳ 配置虚拟环境与依赖
5. ⏳ 实现各功能模块
6. ⏳ 测试验证

### 待解决问题
- [ ] 选择具体的 pitch 提取算法（pyin vs crepe）
- [ ] 确定 embedding 维度（128 vs 512）
- [ ] 设计 style_summary 的生成逻辑（规则 vs 简单模型）

### 性能考虑
- 音频预处理采样率：16kHz（平衡质量与速度）
- Batch处理：暂不考虑，单文件分析即可

---

## 技术备忘

### librosa 常用功能
```python
# 加载音频
y, sr = librosa.load(path, sr=16000)

# 提取pitch（基频）
f0, voiced_flag, voiced_probs = librosa.pyin(y, fmin=80, fmax=400)

# MFCC（音色特征）
mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

# RMS能量
rms = librosa.feature.rms(y=y)
```

### pyannote.audio 使用
```python
from pyannote.audio import Inference

# 加载模型
inference = Inference("pyannote/embedding", device="cpu")

# 提取embedding
embedding = inference("audio.wav")
```

---

## 后续计划

### Phase 2: 服务化（预计时间：1-2天）
- FastAPI 服务搭建
- 文件上传 endpoint
- 异步处理支持
- 错误处理与日志

### Phase 3: 前端（预计时间：2-3天）
- 音频上传界面
- 浏览器录音功能
- 结果可视化（图表展示pitch/energy变化）

### Phase 4: 声音克隆（核心功能）
- TTS 模型集成（GPT-SoVITS / XTTS）
- 古诗文朗读生成
- 风格参数调控

### Phase 5: LLM讲解系统
- 古诗文语料库
- Prompt engineering
- 对话式讲解

---

## 参考资料

### 音频处理
- [librosa documentation](https://librosa.org/doc/latest/index.html)
- [pyannote.audio](https://github.com/pyannote/pyannote-audio)

### 相关论文
- Speaker embedding: "X-vectors: Robust DNN Embeddings for Speaker Recognition"
- Prosody modeling: "Towards End-to-End Prosody Transfer for Expressive Speech Synthesis"

---

*持续更新中...*
