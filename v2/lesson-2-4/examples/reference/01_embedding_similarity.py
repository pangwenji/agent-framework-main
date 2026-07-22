"""
知识点：Embedding 与相似度 — 文本转向量后，用余弦相似度衡量「有多像」。

运行（在 lesson-2-4 目录）：
  uv run python examples/reference/01_embedding_similarity.py
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from llama_index.core.embeddings import MockEmbedding
from llama_index.embeddings.dashscope import DashScopeEmbedding

_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _ROOT / ".env"
load_dotenv(_ENV_FILE)


def get_api_key() -> str:
    if not _ENV_FILE.exists():
        return ""
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def cosine_similarity(a: list[float], b: list[float]) -> float:
    va = np.asarray(a, dtype=np.float64)
    vb = np.asarray(b, dtype=np.float64)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    if denom == 0.0:
        return 0.0
    return float(np.dot(va, vb) / denom)


def main() -> None:
    samples = [
        "机械键盘支持蓝牙双模连接。",
        "这款键盘可以通过蓝牙配对。",
        "主动降噪耳机适合通勤使用。",
    ]

    api_key = get_api_key()
    if api_key:
        model_name = os.getenv("DASHSCOPE_EMBED_MODEL", "text-embedding-v2")
        print(f"使用 DashScopeEmbedding: {model_name}")
        embed_model = DashScopeEmbedding(model_name=model_name, api_key=api_key)
        vectors = embed_model.get_text_embedding_batch(samples)
    else:
        print(
            "未配置 DASHSCOPE_API_KEY：MockEmbedding 的向量不具备语义意义，"
            "下面用手工二维向量演示余弦相似度；配置 Key 后可用真实 embedding 对比三句话。",
        )
        _ = MockEmbedding(embed_dim=8).get_text_embedding_batch(samples)
        print("(Mock 批次调用仅用于展示 API 形态，向量不参与下面的相似度计算。)\n")
        vectors = [
            [1.0, 0.2],
            [0.92, 0.22],
            [0.15, 0.98],
        ]

    print("用于相似度计算的向量组维度:", len(vectors), "×", len(vectors[0]))
    pairs = [(0, 1, "同主题（键盘+蓝牙）"), (0, 2, "不同主题（键盘 vs 耳机）")]
    for i, j, label in pairs:
        sim = cosine_similarity(vectors[i], vectors[j])
        print(f"\n{label}")
        print(f"  [{i}] {samples[i]}")
        print(f"  [{j}] {samples[j]}")
        print(f"  cosine_sim ≈ {sim:.4f}")

    print(
        "\n小结：余弦相似度越接近 1，方向越一致；教学上常把它当作「语义近」的一种度量。"
        "真实业务里还要考虑域外词、语种与 embedding 模型是否匹配。",
    )


if __name__ == "__main__":
    main()
