"""
音频加载与预处理模块

负责：
1. 加载各种格式的音频文件（wav, mp3, flac, mp4等）
2. 所有非 WAV 格式自动转换为 WAV（确保兼容性）
3. 统一采样率到16kHz
4. 转换为单声道
5. 返回标准化的音频数据

处理流程：
- WAV 文件：直接加载
- 其他格式（MP3/MP4/FLAC/AAC/M4A/OGG）：先用 ffmpeg 转为临时 WAV → 加载 → 自动清理
"""

import librosa
import soundfile as sf
import numpy as np
import subprocess
import tempfile
import os
from pathlib import Path
from typing import Tuple, Optional


class AudioLoadError(Exception):
    """音频加载异常"""
    pass


def _check_ffmpeg() -> bool:
    """
    检查系统是否安装了 ffmpeg

    Returns:
        bool: 是否安装
    """
    try:
        subprocess.run( #subprocess模块用于执行系统命令，连接它们的输入/输出/错误管道，并获得它们的返回码。
            ['ffmpeg', '-version'],
            stdout=subprocess.DEVNULL, #用DEVNULL屏蔽输出, 静默检测
            stderr=subprocess.DEVNULL,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def _convert_to_wav(
    input_path: str,
    output_path: Optional[str] = None,
    sample_rate: int = 16000
) -> str:
    """
    使用 ffmpeg 将音频/视频文件转换为 WAV 格式

    Args:
        input_path: 输入文件路径
        output_path: 输出 WAV 路径（None 则使用临时文件）
        sample_rate: 目标采样率

    Returns:
        str: 输出 WAV 文件路径

    Raises:
        AudioLoadError: 转换失败
    """
    if not _check_ffmpeg():
        raise AudioLoadError(
            "未找到 ffmpeg，无法处理 mp4 等格式。\n"
            "请安装 ffmpeg:\n"
            "  macOS: brew install ffmpeg\n"
            "  Ubuntu: sudo apt-get install ffmpeg\n"
            "  Windows: 从 https://ffmpeg.org/download.html 下载"
        )

    # 创建输出路径
    if output_path is None:
        # 使用临时文件
        temp_fd, output_path = tempfile.mkstemp(suffix='.wav')
        os.close(temp_fd)  # 关闭文件描述符，让 ffmpeg 写入

    try:
        # 使用 ffmpeg 转换
        # -i: 输入文件
        # -vn: 不处理视频（只提取音频）
        # -acodec pcm_s16le: 使用 PCM 16-bit 编码
        # -ar: 采样率
        # -ac 1: 单声道
        # -y: 覆盖输出文件
        cmd = [
            "ffmpeg",
            "-i", input_path,     # 输入文件（mp4）
            "-vn",                # 移除视频流
            "-ac", "1",           # 转单声道
            "-ar", str(sample_rate),       # 重采样到 16k
            "-sample_fmt", "s16", # 强制 16-bit PCM（SpeechBrain 必须）
            "-y",                 # 覆盖输出
            output_path           # 输出 wav
        ]

        subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )

        return output_path

    except subprocess.CalledProcessError as e:
        # 删除可能创建的临时文件
        if os.path.exists(output_path):
            os.remove(output_path)

        error_msg = e.stderr.decode('utf-8', errors='ignore') if e.stderr else str(e)
        raise AudioLoadError(f"ffmpeg 转换失败: {error_msg}")
    except Exception as e:
        if os.path.exists(output_path):
            os.remove(output_path)
        raise AudioLoadError(f"音频转换失败: {str(e)}")


def load_audio(
    audio_path: str,
    target_sr: int = 16000,
    mono: bool = True,
    normalize: bool = True
) -> Tuple[np.ndarray, int, float]:
    """
    加载音频文件并进行预处理

    Args:
        audio_path: 音频文件路径
        target_sr: 目标采样率（默认16kHz，适合语音处理）
        mono: 是否转换为单声道（默认True）
        normalize: 是否归一化音量（默认True）

    Returns:
        tuple: (waveform, sample_rate, duration)
            - waveform: numpy数组，音频波形
            - sample_rate: 采样率
            - duration: 时长（秒）

    Raises:
        AudioLoadError: 文件不存在或格式不支持
    """
    # 检查文件是否存在
    audio_file = Path(audio_path)
    if not audio_file.exists():
        raise AudioLoadError(f"音频文件不存在: {audio_path}")

    # 检查文件扩展名
    supported_formats = {'.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac', '.mp4'}
    if audio_file.suffix.lower() not in supported_formats:
        raise AudioLoadError(
            f"不支持的音频格式: {audio_file.suffix}. "
            f"支持的格式: {', '.join(supported_formats)}"
        )

    # 非 WAV 格式统一转换为 WAV（确保兼容性和质量）
    temp_wav_path = None
    file_ext = audio_file.suffix.lower()

    try:
        if file_ext != '.wav':
            # 所有非 WAV 格式都先转换
            format_emoji = {
                '.mp4': '🎬',
                '.mp3': '🎵',
                '.m4a': '🎵',
                '.aac': '🎵',
                '.flac': '🎵',
                '.ogg': '🎵'
            }
            emoji = format_emoji.get(file_ext, '🎵')

            print(f"  {emoji} 检测到 {file_ext.upper()} 格式，转换为 WAV...")
            temp_wav_path = _convert_to_wav(audio_path, sample_rate=target_sr)
            actual_path = temp_wav_path
            print(f"  ✅ 转换成功")
        else:
            actual_path = audio_path

        # 使用librosa加载音频（已经是标准 WAV 格式）
        waveform, sr = librosa.load(
            actual_path,
            sr=target_sr,
            mono=mono
        )

        # 归一化处理
        if normalize and waveform.size > 0:
            # 峰值归一化到[-1, 1]
            max_val = np.abs(waveform).max()
            if max_val > 0:
                waveform = waveform / max_val

        # 计算时长
        duration = len(waveform) / sr

        # 基本验证
        if duration < 0.1:
            raise AudioLoadError(f"音频时长过短: {duration:.2f}秒")

        if duration > 300:  # 超过5分钟警告
            print(f"⚠️  警告: 音频较长 ({duration:.1f}秒)，处理可能需要时间")

        return waveform, sr, duration

    except Exception as e:
        if isinstance(e, AudioLoadError):
            raise
        raise AudioLoadError(f"音频加载失败: {str(e)}")
    finally:
        # 清理临时 WAV 文件
        if temp_wav_path and os.path.exists(temp_wav_path):
            try:
                os.remove(temp_wav_path)
            except Exception:
                pass  # 忽略清理错误


def get_audio_info(audio_path: str) -> dict:
    """
    获取音频文件的基本信息（不加载完整音频）

    Args:
        audio_path: 音频文件路径

    Returns:
        dict: 包含文件信息的字典
    """
    audio_file = Path(audio_path)

    if not audio_file.exists():
        raise AudioLoadError(f"音频文件不存在: {audio_path}")

    # 非 WAV 格式统一转换为 WAV 再获取信息
    temp_wav_path = None
    file_ext = audio_file.suffix.lower()

    try:
        if file_ext != '.wav':
            # 转换为临时 WAV
            temp_wav_path = _convert_to_wav(audio_path)
            actual_path = temp_wav_path
        else:
            actual_path = audio_path

        # 使用 soundfile 获取信息（WAV 格式快速可靠）
        info = sf.info(actual_path)

        return {
            "file_name": audio_file.name,
            "format": audio_file.suffix.upper().replace('.', '') if file_ext != '.wav' else info.format,
            "subtype": info.subtype,
            "sample_rate": info.samplerate,
            "channels": info.channels,
            "duration": info.duration,
            "frames": info.frames,
            "file_size_mb": audio_file.stat().st_size / (1024 * 1024)
        }

    finally:
        # 清理临时 WAV 文件
        if temp_wav_path and os.path.exists(temp_wav_path):
            try:
                os.remove(temp_wav_path)
            except Exception:
                pass


def validate_audio(waveform: np.ndarray, sr: int) -> bool:
    """
    验证音频数据的有效性

    Args:
        waveform: 音频波形
        sr: 采样率

    Returns:
        bool: 是否有效
    """
    # 检查是否为空
    if waveform.size == 0:
        return False

    # 检查是否全为静音
    if np.abs(waveform).max() < 1e-6:
        return False

    # 检查采样率是否合理
    if sr < 8000 or sr > 48000:
        return False

    # 检查是否包含NaN或Inf
    if np.any(np.isnan(waveform)) or np.any(np.isinf(waveform)):
        return False

    return True


if __name__ == "__main__":
    # 测试代码
    import sys

    if len(sys.argv) > 1:
        test_path = sys.argv[1]

        print(f"🎵 测试音频加载: {test_path}")
        print("=" * 50)

        # 获取音频信息
        info = get_audio_info(test_path)
        print(f"\n文件信息:")
        for key, value in info.items():
            print(f"  {key}: {value}")

        # 加载音频
        waveform, sr, duration = load_audio(test_path)
        print(f"\n加载结果:")
        print(f"  波形形状: {waveform.shape}")
        print(f"  采样率: {sr} Hz")
        print(f"  时长: {duration:.2f} 秒")
        print(f"  有效性检查: {'✅ 通过' if validate_audio(waveform, sr) else '❌ 失败'}")
    else:
        print("用法: python audio_loader.py <audio_file_path>")
