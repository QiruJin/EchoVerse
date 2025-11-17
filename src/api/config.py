"""
API 配置管理

使用 pydantic-settings 加载环境变量和配置。
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import os


class Settings(BaseSettings):
    """API 配置"""

    # API 基本配置
    api_title: str = "EchoVerse API"
    api_description: str = "音频分析与声纹提取 API"
    api_version: str = "0.1.0"
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    # 文件上传配置
    max_file_size_mb: int = Field(default=50, alias="MAX_FILE_SIZE_MB")
    upload_dir: str = Field(default="./uploads", alias="UPLOAD_DIR")

    # 支持的音频格式
    supported_formats: List[str] = [
        ".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac", ".mp4"
    ]

    # 模型配置
    default_embedding_model: str = Field(
        default="speechbrain/spkrec-ecapa-voxceleb",
        alias="DEFAULT_EMBEDDING_MODEL"
    )

    # CORS 配置
    cors_origins: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:8080"
        ],
        alias="CORS_ORIGINS"
    )

    # 日志配置
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # 超时配置（秒）
    analysis_timeout: int = Field(default=300, alias="ANALYSIS_TIMEOUT")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    @property
    def max_file_size_bytes(self) -> int:
        """返回字节为单位的最大文件大小"""
        return self.max_file_size_mb * 1024 * 1024

    def ensure_upload_dir(self):
        """确保上传目录存在"""
        os.makedirs(self.upload_dir, exist_ok=True)


# 全局配置实例
settings = Settings()

# 确保上传目录存在
settings.ensure_upload_dir()
