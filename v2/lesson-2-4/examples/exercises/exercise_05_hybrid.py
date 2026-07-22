"""
练习 E：BM25 + 向量的 RRF 混合检索

任务：
1. 准备一小批节点（可先切分 Document）。
2. 分别用向量检索与 BM25Retriever 对同一查询各取 top_k。
3. 用 QueryFusionRetriever(mode=RECIPROCAL_RANK, num_queries=1) 合并结果并打印。

注意：fusion 初始化需要可解析的 Settings.llm（可用 MockLLM）。

提示：可参考 ../reference/05_hybrid_retrieval.py
"""

from __future__ import annotations

# TODO: BM25Retriever + QueryFusionRetriever + MockLLM


def main() -> None:
    pass


if __name__ == "__main__":
    main()
