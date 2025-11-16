#!/usr/bin/env python3
"""
EchoVerse 基础分析示例

演示如何使用 EchoVerse 分析音频文件。
"""

import sys
import json
import argparse
from pathlib import Path

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analyzer import analyze


def main():
    parser = argparse.ArgumentParser(
        description="EchoVerse 音频分析器 - 提取声音特征与风格",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python examples/basic_analysis.py sample.wav
  python examples/basic_analysis.py sample.wav --no-embedding
  python examples/basic_analysis.py sample.wav --output result.json
        """
    )

    parser.add_argument(
        "audio",
        help="音频文件路径（支持 wav, mp3, flac, ogg, m4a, aac, mp4）"
    )

    parser.add_argument(
        "--no-embedding",
        action="store_true",
        help="跳过说话人嵌入提取（加快速度）"
    )

    parser.add_argument(
        "--output", "-o",
        help="将结果保存到JSON文件"
    )

    parser.add_argument(
        "--embedding-model",
        default="speechbrain/spkrec-ecapa-voxceleb",
        help="说话人嵌入模型（默认: ECAPA-TDNN）"
    )

    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细信息"
    )

    args = parser.parse_args()

    # 检查文件是否存在
    audio_path = Path(args.audio)
    if not audio_path.exists():
        print(f"❌ 错误: 文件不存在 - {args.audio}")
        return 1

    try:
        # 分析音频
        result = analyze(
            str(audio_path),
            include_embedding=not args.no_embedding,
            embedding_model=args.embedding_model
        )

        # 准备输出（嵌入向量太长，截断或完全保存）
        if args.output:
            # 保存完整结果到文件
            output_path = Path(args.output)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"\n💾 结果已保存到: {output_path}")

        # 终端显示（截断嵌入向量）
        display_result = result.copy()
        if (result.get("speaker_embedding") and
                result["speaker_embedding"].get("embedding")):
            display_result["speaker_embedding"]["embedding"] = \
                result["speaker_embedding"]["embedding"][:10] + ["... (truncated)"]

        if args.verbose:
            print("\n" + "=" * 70)
            print("📄 完整分析结果:")
            print("=" * 70)
            print(json.dumps(display_result, ensure_ascii=False, indent=2))
        else:
            # 简洁输出
            print("\n" + "=" * 70)
            print("📊 分析摘要:")
            print("=" * 70)
            print(f"\n文件: {result['audio_info']['file_name']}")
            print(f"时长: {result['audio_info']['duration']:.2f} 秒")
            print(f"\n风格: {result['style_summary']['overall']}")
            print(f"\n详细特征:")
            print(f"  • 音高: {result['acoustic_features']['pitch']['mean']:.1f} Hz "
                  f"({result['style_summary']['pitch_description']})")
            print(f"  • 语速: {result['acoustic_features']['speaking_rate']['syllables_per_second']:.1f} 音节/秒 "
                  f"({result['style_summary']['rate_description']})")
            print(f"  • 停顿: {result['acoustic_features']['pauses']['num_pauses']} 处")
            print(f"  • 表达力: {result['style_summary']['expressiveness']}")

            if result["speaker_embedding"].get("dimension"):
                print(f"\n🎙️  声纹特征:")
                print(f"  • 嵌入维度: {result['speaker_embedding']['dimension']}")
                print(f"  • 向量范数: {result['speaker_embedding']['norm']:.4f}")

            print(f"\n⏱️  分析耗时: {result['metadata']['analysis_time']:.2f} 秒")
            print("=" * 70)

        return 0

    except Exception as e:
        print(f"\n❌ 分析失败: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
