# 🚀 EchoVerse API 使用指南

EchoVerse FastAPI 后端服务文档

---

## 📋 目录

- [快速开始](#快速开始)
- [API 端点](#api-端点)
- [使用示例](#使用示例)
- [错误处理](#错误处理)
- [部署指南](#部署指南)

---

## 🏁 快速开始

### 1. 安装依赖

```bash
# 安装核心依赖
pip install -r requirements.txt

# 安装 API 依赖
pip install -r requirements-api.txt
```

### 2. 配置环境变量（可选）

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置（可选，使用默认值也可以）
nano .env
```

### 3. 启动服务

#### 开发模式（自动重载）

```bash
uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

#### 生产模式（多进程）

```bash
uvicorn src.api.main:app --workers 4 --host 0.0.0.0 --port 8000
```

#### 简单模式（一键启动, 有reload）

```bash
./start_api.sh
```

### 4. 访问 API 文档

启动后访问：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## 🔌 API 端点

### 1. 分析音频 `POST /api/v1/analyze`

上传音频文件并获取完整分析结果。

**请求参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `file` | File | ✅ | - | 音频文件 |
| `include_embedding` | bool | ❌ | true | 是否提取声纹 |
| `embedding_model` | string | ❌ | ECAPA-TDNN | 声纹模型名称 |

**支持格式**: WAV, MP3, FLAC, OGG, M4A, AAC, MP4

**文件大小限制**: 50MB（可配置）

**响应示例**:

```json
{
  "success": true,
  "data": {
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
        "max": 245.8
      },
      "speaking_rate": {
        "syllables_per_second": 4.2
      },
      "pauses": {
        "num_pauses": 3,
        "total_pause_duration": 1.2
      }
    },
    "speaker_embedding": {
      "embedding": [0.123, -0.456, ...],
      "dimension": 192,
      "norm": 12.3456
    },
    "style_summary": {
      "overall": "音调适中，语速中等，节奏适中，表达力丰富"
    },
    "metadata": {
      "analysis_time": 8.52,
      "model_version": "0.1.0"
    }
  }
}
```

---

### 2. 健康检查 `GET /api/v1/health`

检查服务状态。

**响应示例**:

```json
{
  "status": "healthy",
  "version": "0.1.0",
  "supported_formats": ["wav", "mp3", "flac", "ogg", "m4a", "aac", "mp4"]
}
```

---

### 3. 支持格式 `GET /api/v1/formats`

获取所有支持的音频格式。

**响应示例**:

```json
{
  "formats": ["wav", "mp3", "flac", "ogg", "m4a", "aac", "mp4"],
  "description": {
    "wav": "WAV - 无损音频（推荐，最快）",
    "mp3": "MP3 - 压缩音频",
    "mp4": "MP4 - 视频文件（自动提取音频）"
  }
}
```

---

## 💻 使用示例

### curl 示例

#### 基础分析

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@sample.wav" \
  -F "include_embedding=true"
```

#### 跳过声纹提取（更快）

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@sample.mp3" \
  -F "include_embedding=false"
```

#### 保存结果到文件

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@sample.wav" \
  | jq > result.json
```

---

### Python requests 示例

#### 基础分析

```python
import requests
import json

# 上传文件
files = {'file': open('sample.wav', 'rb')}
data = {'include_embedding': True}

response = requests.post(
    'http://localhost:8000/api/v1/analyze',
    files=files,
    data=data
)

# 解析结果
result = response.json()
print(json.dumps(result, ensure_ascii=False, indent=2))

# 访问特定字段
if result['success']:
    summary = result['data']['style_summary']['overall']
    print(f"风格: {summary}")
```

#### 批量处理

```python
import requests
from pathlib import Path

audio_dir = Path("audio_files")
results = []

for audio_file in audio_dir.glob("*.wav"):
    with open(audio_file, 'rb') as f:
        files = {'file': f}
        data = {'include_embedding': False}  # 跳过嵌入，加快速度

        response = requests.post(
            'http://localhost:8000/api/v1/analyze',
            files=files,
            data=data
        )

        result = response.json()
        results.append({
            'file': audio_file.name,
            'result': result
        })

# 保存所有结果
with open('batch_results.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
```

---

### JavaScript (Fetch API) 示例

```javascript
async function analyzeAudio(file) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('include_embedding', 'true');

  const response = await fetch('http://localhost:8000/api/v1/analyze', {
    method: 'POST',
    body: formData
  });

  const result = await response.json();

  if (result.success) {
    console.log('分析成功!');
    console.log('风格:', result.data.style_summary.overall);
    console.log('音高:', result.data.acoustic_features.pitch.mean, 'Hz');
  } else {
    console.error('分析失败:', result.error.message);
  }
}

// 在 HTML 中使用
document.getElementById('fileInput').addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (file) {
    analyzeAudio(file);
  }
});
```

---

## ⚠️ 错误处理

### 错误响应格式

所有错误都返回统一格式：

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "人类可读的错误信息",
    "details": "详细错误信息（可选）"
  }
}
```

### 错误码参考

| 错误码 | HTTP 状态码 | 说明 |
|--------|-------------|------|
| `INVALID_FORMAT` | 400 | 不支持的音频格式 |
| `FILE_TOO_LARGE` | 413 | 文件大小超过限制 |
| `MISSING_FILE` | 400 | 未提供文件 |
| `AUDIO_LOAD_ERROR` | 400 | 音频加载失败 |
| `ANALYSIS_FAILED` | 500 | 分析过程失败 |
| `INTERNAL_ERROR` | 500 | 服务器内部错误 |

### 错误处理示例

```python
import requests

try:
    response = requests.post(
        'http://localhost:8000/api/v1/analyze',
        files={'file': open('sample.wav', 'rb')}
    )
    response.raise_for_status()  # 抛出 HTTP 错误

    result = response.json()

    if not result['success']:
        error = result['error']
        print(f"错误 [{error['code']}]: {error['message']}")
        if error.get('details'):
            print(f"详情: {error['details']}")
    else:
        # 处理成功结果
        print("分析成功!")

except requests.exceptions.RequestException as e:
    print(f"请求失败: {e}")
```

---

## 🚀 部署指南

### 生产环境配置

```bash
# .env 文件
API_HOST=0.0.0.0
API_PORT=8000
MAX_FILE_SIZE_MB=50
LOG_LEVEL=INFO
CORS_ORIGINS=https://your-frontend.com
```

### 使用 systemd 部署

创建 `/etc/systemd/system/echoverse.service`:

```ini
[Unit]
Description=EchoVerse API Service
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/EchoVerse
Environment="PATH=/path/to/venv/bin"
ExecStart=/path/to/venv/bin/uvicorn src.api.main:app --workers 4 --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl enable echoverse
sudo systemctl start echoverse
sudo systemctl status echoverse
```

### 使用 Docker 部署

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt requirements-api.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-api.txt

# 安装 ffmpeg
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# 复制代码
COPY . .

# 创建上传目录
RUN mkdir -p uploads

# 暴露端口
EXPOSE 8000

# 启动服务
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

构建和运行：

```bash
docker build -t echoverse-api .
docker run -p 8000:8000 -v $(pwd)/uploads:/app/uploads echoverse-api
```

### 使用 Nginx 反向代理

```nginx
server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # 超时设置（分析可能需要时间）
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

---

## 📊 性能优化

### 1. 跳过声纹提取

如果不需要声纹特征，设置 `include_embedding=false` 可以加快 5-10 倍：

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@sample.wav" \
  -F "include_embedding=false"
```

### 2. 使用 WAV 格式

WAV 格式无需转换，处理最快：

```bash
# 最快 ✅
curl -X POST http://localhost:8000/api/v1/analyze -F "file=@sample.wav"

# 较慢（需要转换）
curl -X POST http://localhost:8000/api/v1/analyze -F "file=@sample.mp4"
```

### 3. 调整 Worker 数量

根据 CPU 核心数调整：

```bash
# 4 核 CPU
uvicorn src.api.main:app --workers 4

# 8 核 CPU
uvicorn src.api.main:app --workers 8
```

---

## 🔧 故障排查

### 问题：模型下载慢

**解决方案**：配置 Hugging Face 镜像

```bash
export HF_ENDPOINT=https://hf-mirror.com
uvicorn src.api.main:app --reload
```

### 问题：文件上传失败

**检查项**：
1. 文件大小是否超过限制（默认 50MB）
2. 文件格式是否支持
3. ffmpeg 是否安装（处理非 WAV 格式需要）

### 问题：分析超时

**解决方案**：调整超时配置

```bash
# .env
ANALYSIS_TIMEOUT=600
```

---

## 📞 支持

- 查看完整文档：`README.md`
- 技术细节：`DEVELOPMENT.md`
- 提交 Issue: https://github.com/your-repo/issues

---

**EchoVerse API v0.1.0** - 音频分析与声纹提取服务
