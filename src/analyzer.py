"""
核心分析模块 - 整合所有功能

这是 EchoVerse 的主入口，提供统一的 analyze() 接口。
整合了音频加载、声学特征提取、说话人嵌入等所有功能。
"""

import time
import os
from typing import Dict, Optional
from pathlib import Path

from .audio_loader import load_audio, get_audio_info, AudioLoadError, _convert_to_wav
from .acoustic_features import extract_all_features
from .speaker_embedding import extract_speaker_embedding


def analyze(
    audio_path: str,
    include_embedding: bool = True,
    embedding_model: str = "speechbrain/spkrec-ecapa-voxceleb"
) -> Dict:
    """
    分析音频文件，提取完整的声音特征

    这是 EchoVerse 的核心函数，返回包含以下信息的完整JSON：
    - audio_info: 音频基本信息（时长、采样率等）
    - acoustic_features: 声学特征（音高、能量、语速等）
    - speaker_embedding: 说话人声纹向量（可选）
    - style_summary: 说话风格摘要

    Args:
        audio_path: 音频文件路径
        include_embedding: 是否提取说话人嵌入（默认True，但会较慢）
        embedding_model: 说话人嵌入模型名称

    Returns:
        dict: 完整的分析结果

    Raises:
        AudioLoadError: 音频加载失败
        RuntimeError: 分析过程出错

    Example:
        >>> result = analyze("sample.wav")
        >>> print(result['style_summary']['overall'])
        >>> # '音调适中，语速中等，表达力丰富'
    """
    start_time = time.time()

    print(f"\n🎵 EchoVerse 音频分析")
    print("=" * 60)
    print(f"文件: {Path(audio_path).name}")

    # ============================================================
    # 预处理：检查格式，非 WAV 格式统一转换（只转换一次！）
    # ============================================================
    audio_file = Path(audio_path)
    file_ext = audio_file.suffix.lower()
    temp_wav_path = None
    processing_path = audio_path  # 实际处理的文件路径

    try:
        if file_ext != '.wav':
            # 非 WAV 格式，转换为临时 WAV（所有后续操作都用这个文件）
            format_emoji = {
                '.mp4': '🎬',
                '.mp3': '🎵',
                '.m4a': '🎵',
                '.aac': '🎵',
                '.flac': '🎵',
                '.ogg': '🎵'
            }
            emoji = format_emoji.get(file_ext, '🎵')

            print(f"\n[预处理] {emoji} 检测到 {file_ext.upper()} 格式，转换为 WAV...")
            temp_wav_path = _convert_to_wav(audio_path, sample_rate=16000)
            processing_path = temp_wav_path
            print(f"         ✅ 转换成功，后续操作将使用 WAV 格式")
        else:
            print(f"\n[预处理] ✅ 已是 WAV 格式，无需转换")

        # ============================================================
        # 1. 获取音频基本信息（使用 WAV 文件）
        # ============================================================
        print("\n[1/4] 读取音频信息...")
        try:
            audio_info = get_audio_info(processing_path)
            print(f"  ✅ 时长: {audio_info['duration']:.2f}秒")
            print(f"  ✅ 采样率: {audio_info['sample_rate']} Hz")
        except Exception as e:
            raise AudioLoadError(f"无法读取音频信息: {str(e)}")

        # ============================================================
        # 2. 加载音频（使用 WAV 文件）
        # ============================================================
        print("\n[2/4] 加载音频数据...")
        try:
            waveform, sr, duration = load_audio(processing_path)
            print(f"  ✅ 加载成功: {len(waveform)} 采样点")
        except Exception as e:
            raise AudioLoadError(f"音频加载失败: {str(e)}")

        # ============================================================
        # 3. 提取声学特征（使用波形数据）
        # ============================================================
        print("\n[3/4] 提取声学特征...")
        try:
            acoustic_features = extract_all_features(waveform, sr)
            print(f"  ✅ 音高: {acoustic_features['pitch']['mean']:.1f} Hz")
            print(f"  ✅ 语速: {acoustic_features['speaking_rate']['syllables_per_second']:.1f} 音节/秒")
            print(f"  ✅ 停顿: {acoustic_features['pauses']['num_pauses']} 处")
        except Exception as e:
            raise RuntimeError(f"声学特征提取失败: {str(e)}")

        # ============================================================
        # 4. 提取说话人嵌入（使用 WAV 文件，可选）
        # ============================================================
        speaker_data = None
        if include_embedding:
            print("\n[4/4] 提取说话人嵌入 (SpeechBrain ECAPA-TDNN)...")
            try:
                speaker_data = extract_speaker_embedding(
                    processing_path,  # 使用转换后的 WAV 文件
                    model_name=embedding_model,
                    return_stats=True
                )
                print(f"  ✅ 嵌入维度: {speaker_data['dimension']}")
                print(f"  ✅ 向量范数: {speaker_data['norm']:.4f}")
            except Exception as e:
                print(f"  ⚠️  警告: 嵌入提取失败 - {str(e)}")
                print(f"  💡 提示: 首次运行需要下载模型（约 40MB）")
                speaker_data = {
                    "error": str(e),
                    "embedding": None
                }
        else:
            print("\n[4/4] 跳过说话人嵌入提取")
            speaker_data = {"embedding": None, "dimension": 0}

        # ============================================================
        # 5. 生成风格摘要
        # ============================================================
        style_summary = generate_style_summary(acoustic_features, audio_info)

        # 组装最终结果
        result = {
            "success": True,
            "data": {
                "audio_info": {
                    "file_name": audio_info["file_name"],
                    "duration": duration,
                    "sample_rate": sr,
                    "channels": 1,
                    "format": audio_info.get("format", "unknown")
                },
                "acoustic_features": acoustic_features,
                "speaker_embedding": speaker_data,
                "style_summary": style_summary,
                "metadata": {
                    "analysis_time": time.time() - start_time,
                    "model_version": "0.1.0",
                    "embedding_model": embedding_model if include_embedding else None
                }
            }
        }

        elapsed = time.time() - start_time
        print("\n" + "=" * 60)
        print(f"✅ 分析完成! 耗时: {elapsed:.2f} 秒")
        print(f"📊 风格摘要: {style_summary['overall']}")
        print("=" * 60 + "\n")

        return result

    finally:
        # ============================================================
        # 清理：删除临时 WAV 文件
        # ============================================================
        if temp_wav_path and os.path.exists(temp_wav_path):
            try:
                os.remove(temp_wav_path)
                print(f"🧹 已清理临时文件")
            except Exception:
                pass  # 忽略清理错误


def generate_style_summary(acoustic_features: Dict, audio_info: Dict) -> Dict:
    """
    根据声学特征生成说话风格的文字摘要

    Args:
        acoustic_features: 声学特征字典
        audio_info: 音频信息

    Returns:
        dict: 风格摘要
    """
    pitch = acoustic_features["pitch"]
    speaking_rate = acoustic_features["speaking_rate"]
    prosody = acoustic_features["prosody"]
    pauses = acoustic_features["pauses"]

    # 音高描述
    pitch_mean = pitch["mean"]
    if pitch_mean == 0:
        pitch_desc = "未检测到音高"
    elif pitch_mean < 120:
        pitch_desc = "低沉"
    elif pitch_mean < 180:
        pitch_desc = "偏低"
    elif pitch_mean < 220:
        pitch_desc = "适中"
    elif pitch_mean < 260:
        pitch_desc = "偏高"
    else:
        pitch_desc = "高亢"

    # 语速描述
    rate = speaking_rate.get("syllables_per_second", 0)
    if rate < 2.5:
        rate_desc = "缓慢"
    elif rate < 3.5:
        rate_desc = "偏慢"
    elif rate < 4.5:
        rate_desc = "中等"
    elif rate < 5.5:
        rate_desc = "偏快"
    else:
        rate_desc = "快速"

    # 表达力描述
    expressiveness = prosody.get("expressiveness", "适中")

    # 节奏描述
    pause_style = prosody.get("pause_style", "节奏适中")

    # 综合描述
    overall = f"音调{pitch_desc}，语速{rate_desc}，{pause_style}，表达力{expressiveness}"

    return {
        "pitch_description": pitch_desc,
        "rate_description": rate_desc,
        "expressiveness": expressiveness,
        "rhythm": pause_style,
        "overall": overall,
        "details": {
            "pitch_style": prosody.get("pitch_style", "未知"),
            "energy_style": prosody.get("energy_style", "未知"),
            "pause_count": pauses.get("num_pauses", 0),
            "speech_segments": pauses.get("speech_segments", 0)
        }
    }


if __name__ == "__main__":
    # 测试代码
    import sys
    import json

    if len(sys.argv) > 1:
        audio_path = sys.argv[1]

        try:
            # 分析音频
            result = analyze(audio_path, include_embedding=True)

            # 打印JSON结果（嵌入向量太长，截断显示）
            output = result.copy()
            if result["speaker_embedding"] and result["speaker_embedding"].get("embedding"):
                # 只显示前10个值
                output["speaker_embedding"]["embedding"] = \
                    result["speaker_embedding"]["embedding"][:10] + ["... (truncated)"]

            print("\n" + "=" * 60)
            print("📄 完整分析结果 (JSON):")
            print("=" * 60)
            print(json.dumps(output, ensure_ascii=False, indent=2))

        except Exception as e:
            print(f"\n❌ 分析失败: {str(e)}")
            import traceback
            traceback.print_exc()

    else:
        print("=" * 60)
        print("EchoVerse 音频分析器")
        print("=" * 60)
        print("\n用法:")
        print(f"  python -m src.analyzer <audio_file_path>")
        print("\n示例:")
        print(f"  python -m src.analyzer tests/test_audio/sample.wav")
        print("\n支持格式: wav, mp3, flac, ogg, m4a, aac, mp4")
        print("=" * 60)
