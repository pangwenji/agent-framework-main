"""
练习 D：检索参数与后处理

任务：
1. 用同一份索引，各跑一次 top_k=2 与 top_k=5，对比召回条数与内容。
2. 打开 MMR 模式（vector_store_query_mode），观察与默认模式结果差异。
3. （可选）对一批召回结果套 SimilarityPostprocessor，体会阈值对过滤的影响。

提示：可参考 ../reference/04_retrieval_tuning.py
"""

from __future__ import annotations

# TODO: VectorStoreIndex + retriever +（可选）SimilarityPostprocessor


def main() -> None:
    pass


if __name__ == "__main__":
    main()
