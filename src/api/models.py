"""
API 数据模型

定义请求和响应的 Pydantic 模型。
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum


# ============================================================
# 错误码枚举
# ============================================================

class ErrorCode(str, Enum):
    """API 错误码"""
    INVALID_FORMAT = "INVALID_FORMAT"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    ANALYSIS_FAILED = "ANALYSIS_FAILED"
    MODEL_LOAD_ERROR = "MODEL_LOAD_ERROR"
    AUDIO_LOAD_ERROR = "AUDIO_LOAD_ERROR"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    MISSING_FILE = "MISSING_FILE"


# ============================================================
# 响应模型
# ============================================================

class AudioInfo(BaseModel):
    """音频基本信息"""
    file_name: str
    duration: float
    sample_rate: int
    channels: int
    format: str


class PitchFeatures(BaseModel):
    """音高特征"""
    mean: float
    std: float
    min: float
    max: float
    range: float
    median: float
    voiced_ratio: float


class EnergyFeatures(BaseModel):
    """能量特征"""
    mean_rms: float
    std_rms: float
    mean_db: float
    std_db: float
    dynamic_range_db: float


class PauseFeatures(BaseModel):
    """停顿特征"""
    num_pauses: int
    total_pause_duration: float
    pause_ratio: float
    avg_pause_duration: float
    speech_segments: int


class SpeakingRateFeatures(BaseModel):
    """语速特征"""
    syllables_per_second: float
    syllables_per_second_speech: float
    total_syllables: int
    articulation_rate: float


class MFCCFeatures(BaseModel):
    """MFCC 特征"""
    mfcc_mean: List[float]
    mfcc_std: List[float]
    mfcc_delta_mean: List[float]
    mfcc_delta2_mean: List[float]


class ProsodyFeatures(BaseModel):
    """韵律特征"""
    pitch_style: str
    energy_style: str
    pause_style: str
    expressiveness: str


class AcousticFeatures(BaseModel):
    """完整声学特征"""
    pitch: PitchFeatures
    energy: EnergyFeatures
    pauses: PauseFeatures
    speaking_rate: SpeakingRateFeatures
    mfcc: MFCCFeatures
    prosody: ProsodyFeatures


class SpeakerEmbedding(BaseModel):
    """说话人嵌入"""
    embedding: Optional[List[float]] = None
    dimension: int
    norm: Optional[float] = None
    mean: Optional[float] = None
    std: Optional[float] = None
    min: Optional[float] = None
    max: Optional[float] = None
    error: Optional[str] = None


class StyleSummary(BaseModel):
    """风格摘要"""
    pitch_description: str
    rate_description: str
    expressiveness: str
    rhythm: str
    overall: str
    details: Dict[str, Any]


class AnalysisMetadata(BaseModel):
    """分析元数据"""
    analysis_time: float
    model_version: str
    embedding_model: Optional[str] = None


class AnalysisData(BaseModel):
    """分析结果数据"""
    audio_info: AudioInfo
    acoustic_features: AcousticFeatures
    speaker_embedding: SpeakerEmbedding
    style_summary: StyleSummary
    metadata: AnalysisMetadata


class AnalyzeResponse(BaseModel):
    """分析接口响应"""
    success: bool = True
    data: AnalysisData

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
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
                            "max": 245.8,
                            "range": 125.6,
                            "median": 178.9,
                            "voiced_ratio": 0.82
                        },
                        # ... 其他特征省略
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
        }


class ErrorDetail(BaseModel):
    """错误详情"""
    code: ErrorCode
    message: str
    details: Optional[str] = None


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: ErrorDetail

    class Config:
        json_schema_extra = {
            "example": {
                "success": False,
                "error": {
                    "code": "INVALID_FORMAT",
                    "message": "不支持的音频格式",
                    "details": "仅支持 WAV, MP3, FLAC, OGG, M4A, AAC, MP4"
                }
            }
        }


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str = "healthy"
    version: str
    supported_formats: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "0.1.0",
                "supported_formats": ["wav", "mp3", "flac", "ogg", "m4a", "aac", "mp4"]
            }
        }


class FormatsResponse(BaseModel):
    """支持格式响应"""
    formats: List[str]
    description: Dict[str, str]

    class Config:
        json_schema_extra = {
            "example": {
                "formats": ["wav", "mp3", "flac", "ogg", "m4a", "aac", "mp4"],
                "description": {
                    "wav": "WAV - 无损音频（推荐）",
                    "mp3": "MP3 - 压缩音频",
                    "flac": "FLAC - 无损压缩",
                    "mp4": "MP4 - 视频文件（提取音频）"
                }
            }
        }
