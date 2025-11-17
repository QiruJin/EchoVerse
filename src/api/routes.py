"""
API 路由实现

定义所有 API 端点的处理逻辑。
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
from fastapi.responses import JSONResponse
from pathlib import Path
import os
import tempfile
import traceback
from typing import Optional

from .models import (
    AnalyzeResponse,
    ErrorResponse,
    ErrorCode,
    HealthResponse,
    FormatsResponse,
    ErrorDetail
)
from .config import settings
from ..analyzer import analyze
from ..audio_loader import AudioLoadError


# 创建路由器
router = APIRouter(prefix="/api/v1", tags=["audio"])


# ============================================================
# 辅助函数
# ============================================================

def validate_file_size(file: UploadFile) -> None:
    """验证文件大小"""
    # 读取文件到内存以检查大小
    file.file.seek(0, 2)  # 移动到文件末尾
    file_size = file.file.tell()  # 获取当前位置（即文件大小）
    file.file.seek(0)  # 重置到开头

    if file_size > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={
                "code": ErrorCode.FILE_TOO_LARGE,
                "message": f"文件大小超过限制 ({settings.max_file_size_mb}MB)",
                "details": f"文件大小: {file_size / 1024 / 1024:.2f}MB"
            }
        )


def validate_file_format(filename: str) -> None:
    """验证文件格式"""
    file_ext = Path(filename).suffix.lower()
    if file_ext not in settings.supported_formats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": ErrorCode.INVALID_FORMAT,
                "message": f"不支持的音频格式: {file_ext}",
                "details": f"支持的格式: {', '.join(settings.supported_formats)}"
            }
        )


async def save_upload_file(upload_file: UploadFile) -> str:
    """保存上传的文件到临时目录"""
    # 生成临时文件名（保留原始扩展名）
    file_ext = Path(upload_file.filename).suffix
    temp_fd, temp_path = tempfile.mkstemp(
        suffix=file_ext,
        dir=settings.upload_dir
    )

    try:
        # 写入文件
        os.close(temp_fd)  # 关闭文件描述符
        with open(temp_path, 'wb') as f:
            content = await upload_file.read()
            f.write(content)
        return temp_path
    except Exception as e:
        # 清理失败的文件
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": ErrorCode.INTERNAL_ERROR,
                "message": "文件保存失败",
                "details": str(e)
            }
        )


# ============================================================
# API 端点
# ============================================================

@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    responses={
        400: {"model": ErrorResponse, "description": "请求错误"},
        413: {"model": ErrorResponse, "description": "文件过大"},
        500: {"model": ErrorResponse, "description": "服务器错误"}
    },
    summary="分析音频文件",
    description="上传音频文件，提取声学特征和说话人嵌入"
)
async def analyze_audio(
    file: UploadFile = File(..., description="音频文件"),
    include_embedding: bool = Form(True, description="是否提取说话人嵌入"),
    embedding_model: Optional[str] = Form(
        None,
        description="声纹模型名称（默认使用配置文件中的模型）"
    )
):
    """
    分析上传的音频文件

    - **file**: 音频文件（支持 WAV, MP3, FLAC, OGG, M4A, AAC, MP4）
    - **include_embedding**: 是否提取说话人嵌入（默认 true）
    - **embedding_model**: 声纹模型（可选，默认使用 ECAPA-TDNN）

    返回完整的分析结果，包括：
    - 音频基本信息
    - 声学特征（音高、能量、语速、停顿等）
    - 说话人嵌入（可选）
    - 风格摘要
    """
    temp_path = None

    try:
        # 1. 验证文件
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": ErrorCode.MISSING_FILE,
                    "message": "未提供文件",
                    "details": "请上传音频文件"
                }
            )

        validate_file_format(file.filename)
        validate_file_size(file)

        # 2. 保存上传的文件
        temp_path = await save_upload_file(file)

        # 3. 调用分析函数
        model = embedding_model or settings.default_embedding_model
        result = analyze(
            temp_path,
            include_embedding=include_embedding,
            embedding_model=model
        )

        # 4. 返回结果
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=result
        )

    except HTTPException:
        # 重新抛出 HTTP 异常
        raise

    except AudioLoadError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": ErrorCode.AUDIO_LOAD_ERROR,
                "message": "音频加载失败",
                "details": str(e)
            }
        )

    except Exception as e:
        # 捕获所有其他异常
        error_trace = traceback.format_exc()
        print(f"❌ 分析失败: {error_trace}")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": ErrorCode.ANALYSIS_FAILED,
                "message": "分析过程失败",
                "details": str(e)
            }
        )

    finally:
        # 清理临时文件
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="健康检查",
    description="检查服务状态和配置"
)
async def health_check():
    """
    健康检查端点

    返回服务状态和基本信息。
    """
    return HealthResponse(
        status="healthy",
        version=settings.api_version,
        supported_formats=[fmt.replace('.', '') for fmt in settings.supported_formats]
    )


@router.get(
    "/formats",
    response_model=FormatsResponse,
    summary="支持的音频格式",
    description="获取所有支持的音频格式列表"
)
async def get_formats():
    """
    获取支持的音频格式

    返回所有支持的格式及其描述。
    """
    format_descriptions = {
        "wav": "WAV - 无损音频（推荐，最快）",
        "mp3": "MP3 - 压缩音频",
        "flac": "FLAC - 无损压缩",
        "ogg": "OGG - 开源压缩格式",
        "m4a": "M4A - AAC 音频容器",
        "aac": "AAC - 高级音频编码",
        "mp4": "MP4 - 视频文件（自动提取音频）"
    }

    return FormatsResponse(
        formats=[fmt.replace('.', '') for fmt in settings.supported_formats],
        description=format_descriptions
    )
