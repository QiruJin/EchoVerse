#!/usr/bin/env python3
"""
API 测试脚本

测试 EchoVerse API 的基本功能。

用法：
  1. 启动 API 服务：uvicorn src.api.main:app --reload
  2. 运行测试：python test_api.py
"""

import requests
import json
from pathlib import Path


API_BASE_URL = "http://localhost:8000"


def test_health_check():
    """测试健康检查端点"""
    print("\n🧪 测试 1: 健康检查 (GET /api/v1/health)")
    print("-" * 60)

    response = requests.get(f"{API_BASE_URL}/api/v1/health")

    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")

    assert response.status_code == 200, "健康检查失败"
    assert result["status"] == "healthy", "服务状态不健康"
    print("✅ 健康检查通过")

    return result


def test_formats():
    """测试格式查询端点"""
    print("\n🧪 测试 2: 支持格式查询 (GET /api/v1/formats)")
    print("-" * 60)

    response = requests.get(f"{API_BASE_URL}/api/v1/formats")

    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"支持格式: {result['formats']}")

    assert response.status_code == 200, "格式查询失败"
    assert len(result["formats"]) > 0, "没有支持的格式"
    print("✅ 格式查询通过")

    return result


def test_analyze_missing_file():
    """测试缺失文件错误处理"""
    print("\n🧪 测试 3: 缺失文件错误处理")
    print("-" * 60)

    response = requests.post(f"{API_BASE_URL}/api/v1/analyze")

    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")

    assert response.status_code == 422, "应该返回 422 错误"
    assert result["success"] == False, "success 应为 False"
    print("✅ 错误处理正确")

    return result


def test_analyze_without_embedding(audio_file):
    """测试音频分析（不提取嵌入）"""
    print(f"\n🧪 测试 4: 音频分析（不含嵌入）")
    print("-" * 60)
    print(f"测试文件: {audio_file}")

    if not Path(audio_file).exists():
        print(f"⚠️  警告: 测试文件不存在，跳过此测试")
        print(f"   请创建测试音频文件: {audio_file}")
        return None

    # 发送请求（跳过嵌入）
    with open(audio_file, 'rb') as f:
        files = {'file': f}
        data = {'include_embedding': False}

        response = requests.post(
            f"{API_BASE_URL}/api/v1/analyze",
            files=files,
            data=data
        )

    print(f"状态码: {response.status_code}")

    if response.status_code == 200:
        result = response.json()

        # 显示部分结果
        if result.get("success"):
            data = result["data"]
            print(f"\n📊 分析结果:")
            print(f"  文件名: {data['audio_info']['file_name']}")
            print(f"  时长: {data['audio_info']['duration']:.2f} 秒")
            print(f"  采样率: {data['audio_info']['sample_rate']} Hz")
            print(f"  音高: {data['acoustic_features']['pitch']['mean']:.1f} Hz")
            print(f"  语速: {data['acoustic_features']['speaking_rate']['syllables_per_second']:.1f} 音节/秒")
            print(f"  风格: {data['style_summary']['overall']}")
            print(f"  耗时: {data['metadata']['analysis_time']:.2f} 秒")

            # 验证嵌入字段
            embedding_data = data['speaker_embedding']
            assert embedding_data['embedding'] is None, "不含嵌入时 embedding 应为 None"
            print(f"  嵌入状态: 已跳过 ✓")

            print("\n✅ 分析成功（不含嵌入）")
        else:
            print(f"❌ 分析失败: {result.get('error')}")
    else:
        result = response.json()
        print(f"❌ 请求失败:")
        print(json.dumps(result, ensure_ascii=False, indent=2))

    return result


def test_analyze_with_embedding(audio_file):
    """测试音频分析（含 SpeechBrain 嵌入） - 核心测试！"""
    print(f"\n🧪 测试 5: 音频分析（含 SpeechBrain 嵌入） ⭐ 核心测试")
    print("-" * 60)
    print(f"测试文件: {audio_file}")

    if not Path(audio_file).exists():
        print(f"❌ 错误: 测试文件不存在: {audio_file}")
        print(f"   此测试为必需项，无法跳过！")
        raise FileNotFoundError(f"测试音频文件不存在: {audio_file}")

    # 发送请求（包含嵌入）
    with open(audio_file, 'rb') as f:
        files = {'file': f}
        data = {'include_embedding': True}

        print("📤 发送请求...")
        response = requests.post(
            f"{API_BASE_URL}/api/v1/analyze",
            files=files,
            data=data
        )

    print(f"状态码: {response.status_code}")

    # 必须成功
    assert response.status_code == 200, f"分析失败，状态码: {response.status_code}"

    result = response.json()
    assert result.get("success") == True, "API 返回 success=False"

    data = result["data"]

    # 显示基本信息
    print(f"\n📊 分析结果:")
    print(f"  文件名: {data['audio_info']['file_name']}")
    print(f"  时长: {data['audio_info']['duration']:.2f} 秒")
    print(f"  采样率: {data['audio_info']['sample_rate']} Hz")

    # 验证嵌入数据（核心验证！）
    print(f"\n🎯 SpeechBrain 嵌入验证:")
    embedding_data = data['speaker_embedding']

    # 1. 验证嵌入存在
    assert embedding_data is not None, "speaker_embedding 字段为空"
    assert embedding_data.get('embedding') is not None, "embedding 向量为 None"
    print(f"  ✓ 嵌入向量存在")

    # 2. 验证维度（SpeechBrain ECAPA-TDNN 是 192 维）
    embedding_vector = embedding_data['embedding']
    dimension = embedding_data['dimension']

    assert dimension == 192, f"嵌入维度错误: 期望 192，实际 {dimension}"
    assert len(embedding_vector) == 192, f"嵌入向量长度错误: 期望 192，实际 {len(embedding_vector)}"
    print(f"  ✓ 维度正确: {dimension} 维")

    # 3. 验证数值范围（应该是合理的浮点数）
    assert all(isinstance(v, (int, float)) for v in embedding_vector), "嵌入向量包含非数值"
    assert not all(v == 0 for v in embedding_vector), "嵌入向量全为 0（异常）"
    print(f"  ✓ 数值类型正确")

    # 4. 验证统计信息
    norm = embedding_data.get('norm')
    mean = embedding_data.get('mean')
    std = embedding_data.get('std')

    assert norm is not None and norm > 0, f"范数异常: {norm}"
    assert mean is not None, "均值为 None"
    assert std is not None and std > 0, f"标准差异常: {std}"

    print(f"  ✓ 范数: {norm:.4f}")
    print(f"  ✓ 均值: {mean:.4f}")
    print(f"  ✓ 标准差: {std:.4f}")

    # 5. 验证模型名称
    embedding_model = data['metadata'].get('embedding_model')
    assert embedding_model == "speechbrain/spkrec-ecapa-voxceleb", \
        f"模型名称错误: {embedding_model}"
    print(f"  ✓ 模型: {embedding_model}")

    # 6. 显示向量样本
    print(f"  ✓ 向量前 10 个值: {embedding_vector[:10]}")

    print(f"\n⏱️  分析耗时: {data['metadata']['analysis_time']:.2f} 秒")
    print("\n✅ SpeechBrain 嵌入提取成功！所有验证通过！")

    return result


def main():
    print("=" * 60)
    print("🎵 EchoVerse API 测试")
    print("=" * 60)
    print(f"API 地址: {API_BASE_URL}")

    try:
        # 测试 1: 健康检查
        test_health_check()

        # 测试 2: 格式查询
        test_formats()

        # 测试 3: 错误处理
        test_analyze_missing_file()

        # 查找测试文件
        test_files = [
            "tests/test_audio/longyou.mp4",
            "sample.wav",
            "test.wav"
        ]

        test_file = None
        for tf in test_files:
            if Path(tf).exists():
                test_file = tf
                break

        if test_file is None:
            print(f"\n❌ 错误: 未找到测试音频文件")
            print(f"   需要以下任一文件进行完整测试:")
            for tf in test_files:
                print(f"   - {tf}")
            print(f"\n   SpeechBrain 嵌入测试为必需项，无法跳过！")
            return 1

        # 测试 4: 音频分析（不含嵌入）
        test_analyze_without_embedding(test_file)

        # 测试 5: 音频分析（含 SpeechBrain 嵌入） - 核心测试！
        test_analyze_with_embedding(test_file)

        print("\n" + "=" * 60)
        print("✅ 所有测试完成!")
        print("=" * 60)
        print("\n🎯 关键验证:")
        print("  ✓ SpeechBrain ECAPA-TDNN 模型加载成功")
        print("  ✓ 嵌入提取正常（192 维向量）")
        print("  ✓ API 接口工作正常")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n❌ 错误: 无法连接到 API 服务")
        print("请确保 API 服务正在运行:")
        print("  uvicorn src.api.main:app --reload")
        return 1

    except AssertionError as e:
        print(f"\n❌ 断言失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
