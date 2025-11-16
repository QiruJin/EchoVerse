"""
声学特征提取模块

提取语音的声学特征，用于描述说话风格：
1. 音高（Pitch）：基频F0，反映音调高低
2. 语速（Speaking Rate）：估算的每秒音节数
3. 能量（Energy）：音量强度
4. 停顿模式（Pauses）：静音段分布
5. 音色特征（Timbre）：MFCC等音色描述符
6. 韵律特征（Prosody）：音高变化、抑扬顿挫
"""

import numpy as np
import librosa
from typing import Dict, Tuple, Optional


def extract_pitch(
    waveform: np.ndarray,
    sr: int,
    fmin: float = 80.0,
    fmax: float = 400.0
) -> Dict[str, float]:
    """
    提取音高（基频F0）特征

    Args:
        waveform: 音频波形
        sr: 采样率
        fmin: 最低频率（Hz），默认80（男声下限）
        fmax: 最高频率（Hz），默认400（女声上限）

    Returns:
        dict: 音高统计特征
    """
    # 使用pyin算法提取基频（更适合语音）
    f0, voiced_flag, voiced_probs = librosa.pyin(
        waveform,
        fmin=fmin,
        fmax=fmax,
        sr=sr,
        frame_length=2048
    )

    # 过滤掉无声部分
    voiced_f0 = f0[voiced_flag]

    if len(voiced_f0) == 0:
        # 如果没有检测到有效音高，返回默认值
        return {
            "mean": 0.0,
            "std": 0.0,
            "min": 0.0,
            "max": 0.0,
            "range": 0.0,
            "median": 0.0,
            "voiced_ratio": 0.0  # 有声比例
        }

    return {
        "mean": float(np.mean(voiced_f0)),
        "std": float(np.std(voiced_f0)),
        "min": float(np.min(voiced_f0)),
        "max": float(np.max(voiced_f0)),
        "range": float(np.max(voiced_f0) - np.min(voiced_f0)),
        "median": float(np.median(voiced_f0)),
        "voiced_ratio": float(np.sum(voiced_flag) / len(voiced_flag))
    }


def extract_energy(
    waveform: np.ndarray,
    sr: int,
    frame_length: int = 2048,
    hop_length: int = 512
) -> Dict[str, float]:
    """
    提取能量（音量）特征

    Args:
        waveform: 音频波形
        sr: 采样率
        frame_length: 帧长
        hop_length: 跳跃长度

    Returns:
        dict: 能量统计特征
    """
    # 计算RMS能量
    rms = librosa.feature.rms(
        y=waveform,
        frame_length=frame_length,
        hop_length=hop_length
    )[0]

    # 转换为dB
    rms_db = librosa.amplitude_to_db(rms, ref=np.max)

    return {
        "mean_rms": float(np.mean(rms)),
        "std_rms": float(np.std(rms)),
        "mean_db": float(np.mean(rms_db)),
        "std_db": float(np.std(rms_db)),
        "dynamic_range_db": float(np.max(rms_db) - np.min(rms_db))
    }


def detect_pauses(
    waveform: np.ndarray,
    sr: int,
    top_db: int = 30,
    min_silence_len: float = 0.3
) -> Dict[str, any]:
    """
    检测停顿（静音段）

    Args:
        waveform: 音频波形
        sr: 采样率
        top_db: 静音阈值（dB），低于此值视为静音
        min_silence_len: 最小静音时长（秒）

    Returns:
        dict: 停顿统计信息
    """
    # 检测非静音区间
    intervals = librosa.effects.split(
        waveform,
        top_db=top_db,
        frame_length=2048,
        hop_length=512
    )

    if len(intervals) == 0:
        return {
            "num_pauses": 0,
            "total_pause_duration": 0.0,
            "pause_ratio": 1.0,  # 全是静音
            "avg_pause_duration": 0.0,
            "speech_segments": 0
        }

    # 计算静音段
    pauses = []
    for i in range(len(intervals) - 1):
        pause_start = intervals[i][1]
        pause_end = intervals[i + 1][0]
        pause_duration = (pause_end - pause_start) / sr

        if pause_duration >= min_silence_len:
            pauses.append(pause_duration)

    total_duration = len(waveform) / sr
    speech_duration = sum((end - start) / sr for start, end in intervals)
    pause_duration = total_duration - speech_duration

    return {
        "num_pauses": len(pauses),
        "total_pause_duration": float(pause_duration),
        "pause_ratio": float(pause_duration / total_duration) if total_duration > 0 else 0.0,
        "avg_pause_duration": float(np.mean(pauses)) if len(pauses) > 0 else 0.0,
        "speech_segments": len(intervals)
    }


def extract_mfcc(
    waveform: np.ndarray,
    sr: int,
    n_mfcc: int = 13
) -> Dict[str, any]:
    """
    提取MFCC（梅尔频率倒谱系数）音色特征

    Args:
        waveform: 音频波形
        sr: 采样率
        n_mfcc: MFCC系数数量

    Returns:
        dict: MFCC统计特征
    """
    # 提取MFCC
    mfcc = librosa.feature.mfcc(
        y=waveform,
        sr=sr,
        n_mfcc=n_mfcc
    )

    # 计算delta（一阶导数）和delta-delta（二阶导数）
    mfcc_delta = librosa.feature.delta(mfcc)
    mfcc_delta2 = librosa.feature.delta(mfcc, order=2)

    return {
        "mfcc_mean": mfcc.mean(axis=1).tolist(),
        "mfcc_std": mfcc.std(axis=1).tolist(),
        "mfcc_delta_mean": mfcc_delta.mean(axis=1).tolist(),
        "mfcc_delta2_mean": mfcc_delta2.mean(axis=1).tolist()
    }


def estimate_speaking_rate(
    waveform: np.ndarray,
    sr: int,
    pause_info: Dict
) -> Dict[str, float]:
    """
    估算语速

    基于音节检测估算每秒音节数（syllables per second）

    Args:
        waveform: 音频波形
        sr: 采样率
        pause_info: 停顿信息（来自detect_pauses）

    Returns:
        dict: 语速特征
    """
    # 检测音节（简化方法：基于能量峰值）
    # 更精确的方法需要专门的音节检测模型
    rms = librosa.feature.rms(y=waveform)[0]

    # 找到能量峰值（近似音节）
    from scipy.signal import find_peaks

    # 归一化RMS
    rms_norm = (rms - rms.min()) / (rms.max() - rms.min() + 1e-8)

    # 检测峰值
    peaks, _ = find_peaks(
        rms_norm,
        height=0.3,  # 高度阈值
        distance=int(sr / 512 * 0.1)  # 最小间隔（约0.1秒）
    )

    num_syllables = len(peaks)
    duration = len(waveform) / sr
    speech_duration = duration * (1 - pause_info.get("pause_ratio", 0))

    return {
        "syllables_per_second": float(num_syllables / duration) if duration > 0 else 0.0,
        "syllables_per_second_speech": float(num_syllables / speech_duration) if speech_duration > 0 else 0.0,
        "total_syllables": num_syllables,
        "articulation_rate": float(num_syllables / speech_duration) if speech_duration > 0 else 0.0
    }


def extract_prosody(
    pitch_info: Dict,
    energy_info: Dict,
    pause_info: Dict
) -> Dict[str, str]:
    """
    综合韵律特征，生成风格描述

    Args:
        pitch_info: 音高信息
        energy_info: 能量信息
        pause_info: 停顿信息

    Returns:
        dict: 韵律风格描述
    """
    # 音高变化度（抑扬顿挫）
    pitch_variation = pitch_info.get("std", 0) / (pitch_info.get("mean", 1) + 1e-8)

    if pitch_variation < 0.1:
        pitch_style = "平稳"
    elif pitch_variation < 0.2:
        pitch_style = "适中"
    else:
        pitch_style = "起伏明显"

    # 能量变化度
    energy_variation = energy_info.get("std_db", 0)

    if energy_variation < 3:
        energy_style = "音量平稳"
    elif energy_variation < 6:
        energy_style = "音量适中"
    else:
        energy_style = "音量变化大"

    # 停顿风格
    pause_ratio = pause_info.get("pause_ratio", 0)

    if pause_ratio < 0.2:
        pause_style = "节奏紧凑"
    elif pause_ratio < 0.35:
        pause_style = "节奏适中"
    else:
        pause_style = "节奏舒缓"

    return {
        "pitch_style": pitch_style,
        "energy_style": energy_style,
        "pause_style": pause_style,
        "expressiveness": "丰富" if pitch_variation > 0.15 and energy_variation > 5 else "适中" if pitch_variation > 0.1 else "平淡"
    }


def extract_all_features(waveform: np.ndarray, sr: int) -> Dict:
    """
    提取所有声学特征（主入口函数）

    Args:
        waveform: 音频波形
        sr: 采样率

    Returns:
        dict: 完整的声学特征字典
    """
    # 提取各项特征
    pitch_info = extract_pitch(waveform, sr)
    energy_info = extract_energy(waveform, sr)
    pause_info = detect_pauses(waveform, sr)
    mfcc_info = extract_mfcc(waveform, sr)
    speaking_rate = estimate_speaking_rate(waveform, sr, pause_info)
    prosody = extract_prosody(pitch_info, energy_info, pause_info)

    return {
        "pitch": pitch_info,
        "energy": energy_info,
        "pauses": pause_info,
        "mfcc": mfcc_info,
        "speaking_rate": speaking_rate,
        "prosody": prosody
    }


if __name__ == "__main__":
    # 测试代码
    import sys
    from audio_loader import load_audio
    import json

    if len(sys.argv) > 1:
        audio_path = sys.argv[1]

        print(f"🎵 提取声学特征: {audio_path}")
        print("=" * 50)

        # 加载音频
        waveform, sr, duration = load_audio(audio_path)

        # 提取特征
        features = extract_all_features(waveform, sr)

        # 打印结果
        print(json.dumps(features, ensure_ascii=False, indent=2))
    else:
        print("用法: python acoustic_features.py <audio_file_path>")
