#!/usr/bin/env python3
"""
验证 models.py 与 analyzer.py 输出是否匹配

此脚本测试 Pydantic 模型能否正确解析实际的分析结果。
"""

import sys
from pathlib import Path

# 添加 src 到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.analyzer import analyze
from src.api.models import AnalyzeResponse
from pydantic import ValidationError
import json


def verify_models(audio_file: str):
    """验证模型定义与实际输出是否匹配"""

    print("=" * 70)
    print("🔍 验证 models.py 与 analyzer.py 输出匹配性")
    print("=" * 70)

    # Step 1: 运行分析
    print(f"\n📊 Step 1: 分析音频文件")
    print(f"   文件: {audio_file}")

    try:
        result = analyze(audio_file, include_embedding=False)
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        return False

    print(f"✅ 分析完成")

    # Step 2: 验证 Pydantic 模型
    print(f"\n🔬 Step 2: 验证 Pydantic 模型")

    try:
        # 尝试用 Pydantic 模型解析结果
        validated_result = AnalyzeResponse(**result)
        print(f"✅ Pydantic 验证通过!")

    except ValidationError as e:
        print(f"❌ Pydantic 验证失败!")
        print(f"\n错误详情:")
        print(e)
        print(f"\n实际输出结构:")
        print(json.dumps(result, ensure_ascii=False, indent=2, default=str)[:1000])
        return False

    # Step 3: 对比关键字段
    print(f"\n✅ Step 3: 字段对比")

    checks = [
        ("audio_info.file_name", lambda r: r.data.audio_info.file_name),
        ("acoustic_features.pitch.mean", lambda r: r.data.acoustic_features.pitch.mean),
        ("acoustic_features.mfcc.mfcc_mean", lambda r: r.data.acoustic_features.mfcc.mfcc_mean),
        ("acoustic_features.mfcc.mfcc_delta2_mean", lambda r: r.data.acoustic_features.mfcc.mfcc_delta2_mean),
        ("style_summary.overall", lambda r: r.data.style_summary.overall),
    ]

    for field_name, accessor in checks:
        try:
            value = accessor(validated_result)
            print(f"   ✅ {field_name}: OK")
        except Exception as e:
            print(f"   ❌ {field_name}: {e}")
            return False

    # Step 4: 检查 MFCC 字段名
    print(f"\n🎼 Step 4: 特别检查 MFCC 字段")

    mfcc_fields = ["mfcc_mean", "mfcc_std", "mfcc_delta_mean", "mfcc_delta2_mean"]
    actual_mfcc = result["data"]["acoustic_features"]["mfcc"]

    for field in mfcc_fields:
        if field in actual_mfcc:
            print(f"   ✅ {field}: 存在于实际输出")
        else:
            print(f"   ❌ {field}: 不存在于实际输出")
            return False

    # 验证模型字段
    model_mfcc = validated_result.data.acoustic_features.mfcc
    for field in mfcc_fields:
        if hasattr(model_mfcc, field):
            print(f"   ✅ {field}: 存在于模型定义")
        else:
            print(f"   ❌ {field}: 不存在于模型定义")
            return False

    print(f"\n" + "=" * 70)
    print(f"🎉 验证完成: 所有检查通过!")
    print(f"=" * 70)

    return True


def main():
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]

        if not Path(audio_file).exists():
            print(f"❌ 错误: 文件不存在 - {audio_file}")
            return 1

        success = verify_models(audio_file)
        return 0 if success else 1

    else:
        print("=" * 70)
        print("验证 models.py 与 analyzer.py 输出匹配性")
        print("=" * 70)
        print("\n用法:")
        print("  python verify_models.py <audio_file>")
        print("\n示例:")
        print("  python verify_models.py tests/test_audio/sample.wav")
        print("\n此脚本将:")
        print("  1. 运行音频分析")
        print("  2. 使用 Pydantic 模型验证输出")
        print("  3. 检查所有字段是否匹配")
        print("=" * 70)
        return 0


if __name__ == "__main__":
    sys.exit(main())
