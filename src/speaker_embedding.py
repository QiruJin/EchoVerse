"""
说话人嵌入（Speaker Embedding）提取模块

使用 SpeechBrain ECAPA-TDNN 模型提取说话人的声纹特征向量。
这个向量可以用于：
1. 说话人识别
2. 说话人验证
3. 声音克隆的输入特征

✅ Apple Silicon 完美支持：
- 原生支持 M1/M2/M3 Mac
- 使用最新的 PyTorch 2.0+
- 无需降级依赖
- 无需 Hugging Face Token

技术特点：
- 模型：ECAPA-TDNN (Emphasized Channel Attention)
- 训练数据：VoxCeleb1 & VoxCeleb2
- 性能：EER 0.69% on VoxCeleb1-test
- 嵌入维度：192 维

参考：https://speechbrain.github.io/
"""

import torch
import numpy as np
from typing import Optional, Dict, Union
from pathlib import Path
import warnings
import os

# 抑制一些不必要的警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)


class SpeakerEmbeddingExtractor:
    """
    说话人嵌入提取器（基于 SpeechBrain ECAPA-TDNN）

    完美支持 Apple Silicon，无需任何特殊配置。
    """

    def __init__(
        self,
        model_name: str = "speechbrain/spkrec-ecapa-voxceleb",
        device: Optional[str] = None
    ):
        """
        初始化嵌入提取器

        Args:
            model_name: SpeechBrain 模型名称
                - speechbrain/spkrec-ecapa-voxceleb (默认，192维)
                - speechbrain/spkrec-xvect-voxceleb (x-vector, 512维)
            device: 设备（'cpu', 'cuda', 'mps'），None则自动检测
        """
        self.model_name = model_name
        self.device = self._get_device(device)
        self.classifier = None
        self._load_model()

    def _get_device(self, device: Optional[str]) -> str:
        """
        自动检测或验证设备

        Args:
            device: 指定的设备

        Returns:
            str: 设备名称
        """
        if device is not None:
            return device

        # 自动检测
        if torch.cuda.is_available():
            return "cuda"
        #elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            # Apple Silicon GPU (SpeechBrain 支持 MPS！)
        #    return "mps"
        else:
            return "cpu"

    def _load_model(self):
        """
        加载 SpeechBrain 预训练模型

        无需认证，自动从 Hugging Face 下载
        """
        try:
            from speechbrain.pretrained import EncoderClassifier

            print(f"📥 加载模型: {self.model_name}")
            print(f"   设备: {self.device}")

            # 加载预训练模型（无需 Token！）
            self.classifier = EncoderClassifier.from_hparams(
                source=self.model_name,
                savedir=f"pretrained_models/{self.model_name.replace('/', '_')}",
                run_opts={"device": self.device}
            )

            print("✅ 模型加载成功（SpeechBrain ECAPA-TDNN）")
            print(f"   ✨ 完美支持 Apple Silicon，无需配置")

        except ImportError:
            raise RuntimeError(
                "SpeechBrain 未安装。请运行: pip install speechbrain"
            )
        except Exception as e:
            raise RuntimeError(f"模型加载失败: {str(e)}")

    def extract(self, audio_path: str) -> np.ndarray:
        """
        从音频文件提取说话人嵌入

        自动将非 WAV 格式转换为 WAV（与声学特征提取保持一致）

        Args:
            audio_path: 音频文件路径

        Returns:
            np.ndarray: 嵌入向量（192维，ECAPA-TDNN）
        """
        if self.classifier is None:
            raise RuntimeError("模型未初始化")

        if not Path(audio_path).exists():
            raise FileNotFoundError(f"音频文件不存在: {audio_path}")

        # 导入音频转换工具
        from .audio_loader import _convert_to_wav

        # 检查文件格式，非 WAV 格式统一转换
        audio_file = Path(audio_path)
        file_ext = audio_file.suffix.lower()
        temp_wav_path = None

        try:
            # 如果不是 WAV，先转换（确保与声学特征使用相同的音频）
            if file_ext != '.wav':
                temp_wav_path = _convert_to_wav(audio_path, sample_rate=16000)
                actual_path = temp_wav_path
            else:
                actual_path = audio_path

            # 正确加载波形（核心关键点！）
            import torchaudio
            waveform, sr = torchaudio.load(actual_path)

            # 转设备（MPS/CPU/GPU）
            waveform = waveform.to(self.device)

            # SpeechBrain 提取嵌入
            embedding = self.classifier.encode_batch(waveform)

            # 转 numpy
            embedding = embedding.squeeze().cpu().numpy()

            return embedding

        except Exception as e:
            raise RuntimeError(f"嵌入提取失败: {str(e)}")
        finally:
            # 清理临时 WAV 文件
            if temp_wav_path and os.path.exists(temp_wav_path):
                try:
                    os.remove(temp_wav_path)
                except Exception:
                    pass  # 忽略清理错误

    def extract_with_stats(self, audio_path: str) -> Dict:
        """
        提取嵌入并返回统计信息

        Args:
            audio_path: 音频文件路径

        Returns:
            dict: 包含嵌入向量和统计信息
        """
        embedding = self.extract(audio_path)

        return {
            "embedding": embedding.tolist(),
            "dimension": len(embedding),
            "norm": float(np.linalg.norm(embedding)),
            "mean": float(np.mean(embedding)),
            "std": float(np.std(embedding)),
            "min": float(np.min(embedding)),
            "max": float(np.max(embedding))
        }

    def cosine_distance(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        计算两个嵌入向量的余弦距离

        距离越小，说话人越相似
        ECAPA-TDNN 在 VoxCeleb1 测试集上达到 0.69% EER

        Args:
            embedding1: 第一个嵌入向量
            embedding2: 第二个嵌入向量

        Returns:
            float: 余弦距离 [0, 2]，越小越相似
        """
        from scipy.spatial.distance import cdist

        # 确保是 2D 数组 (1, D)
        emb1 = embedding1.reshape(1, -1)
        emb2 = embedding2.reshape(1, -1)

        # 计算余弦距离
        distance = cdist(emb1, emb2, metric="cosine")[0, 0]

        return float(distance)

    def cosine_similarity(
        self,
        embedding1: np.ndarray,
        embedding2: np.ndarray
    ) -> float:
        """
        计算两个嵌入向量的余弦相似度

        Args:
            embedding1: 第一个嵌入向量
            embedding2: 第二个嵌入向量

        Returns:
            float: 余弦相似度 [-1, 1]，越大越相似
        """
        # 相似度 = 1 - 距离
        return 1.0 - self.cosine_distance(embedding1, embedding2)


# 全局单例实例（避免重复加载模型）
_global_extractor: Optional[SpeakerEmbeddingExtractor] = None


def get_extractor(
    model_name: str = "speechbrain/spkrec-ecapa-voxceleb",
    device: Optional[str] = None,
    force_reload: bool = False
) -> SpeakerEmbeddingExtractor:
    """
    获取全局嵌入提取器实例（单例模式）

    Args:
        model_name: 模型名称
        device: 设备
        force_reload: 是否强制重新加载

    Returns:
        SpeakerEmbeddingExtractor: 提取器实例
    """
    global _global_extractor

    if _global_extractor is None or force_reload:
        _global_extractor = SpeakerEmbeddingExtractor(
            model_name=model_name,
            device=device
        )

    return _global_extractor


def extract_speaker_embedding(
    audio_path: str,
    model_name: str = "speechbrain/spkrec-ecapa-voxceleb",
    return_stats: bool = False
) -> Union[np.ndarray, Dict]:
    """
    便捷函数：提取说话人嵌入

    Args:
        audio_path: 音频文件路径
        model_name: 模型名称
        return_stats: 是否返回统计信息

    Returns:
        np.ndarray 或 dict: 嵌入向量或包含统计信息的字典
    """
    extractor = get_extractor(model_name=model_name)

    if return_stats:
        return extractor.extract_with_stats(audio_path)
    else:
        return extractor.extract(audio_path)


if __name__ == "__main__":
    # 测试代码
    import sys
    import json

    if len(sys.argv) > 1:
        audio_path = sys.argv[1]

        print(f"🎙️  提取说话人嵌入: {audio_path}")
        print("=" * 50)

        try:
            # 提取嵌入（带统计信息）
            result = extract_speaker_embedding(audio_path, return_stats=True)

            # 打印统计信息（不打印完整向量，太长了）
            stats = {k: v for k, v in result.items() if k != "embedding"}
            print("\n统计信息:")
            print(json.dumps(stats, ensure_ascii=False, indent=2))

            print(f"\n嵌入向量维度: {result['dimension']}")
            print(f"向量范数: {result['norm']:.4f}")
            print(f"向量前10个值: {result['embedding'][:10]}")

        except Exception as e:
            print(f"❌ 错误: {str(e)}")
            import traceback
            traceback.print_exc()

    else:
        print("=" * 60)
        print("EchoVerse - Speaker Embedding 提取器 (SpeechBrain)")
        print("=" * 60)
        print("\n用法: python speaker_embedding.py <audio_file_path>")
        print("\n特性:")
        print("✅ 完美支持 Apple Silicon (M1/M2/M3)")
        print("✅ 无需 Hugging Face Token")
        print("✅ 自动下载模型（约 40MB）")
        print("✅ 支持 CPU / CUDA / MPS")
        print("\n模型: ECAPA-TDNN (VoxCeleb)")
        print("性能: EER 0.69% on VoxCeleb1-test")
        print("=" * 60)
