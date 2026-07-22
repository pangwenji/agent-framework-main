"""
练习 A：Embedding 与余弦相似度

任务：
1. 任选三句中文短句（或复用 reference 里的例句）。
2. 用 DashScopeEmbedding 或 Mock 模式得到三份向量。
3. 用 numpy 计算第 1 句与第 2、3 句的余弦相似度并打印。

提示：可参考 ../reference/01_embedding_similarity.py
"""

from __future__ import annotations

import numpy as np

# TODO: 从 llama_index 引入合适的 Embedding 类，并加载 dotenv


def cosine_similarity(a: list[float], b: list[float]) -> float:
    # TODO: 实现余弦相似度（注意零向量）
    raise NotImplementedError


def main() -> None:
    # TODO: 准备三句话 → batch 嵌入 → 打印 sim(0,1) 与 sim(0,2)
    pass


if __name__ == "__main__":
    main()
