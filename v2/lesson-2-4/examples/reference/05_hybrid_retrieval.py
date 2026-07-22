"""
知识点：混合检索 — BM25（关键词稀疏匹配）+ 向量检索，并用 RRF 合并排序。

运行（在 lesson-2-4 目录）：
  uv run python examples/reference/05_hybrid_retrieval.py

中文分词演示仅用轻量正则切分，教学够用；生产可替换为分词器或专用 sparse 向量模型。
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from llama_index.core import Document, MockEmbedding, Settings, VectorStoreIndex
from llama_index.core.llms import MockLLM
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.core.retrievers.fusion_retriever import FUSION_MODES
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.retrievers.bm25 import BM25Retriever

_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _ROOT / ".env"
load_dotenv(_ENV_FILE)


def get_api_key() -> str:
    if not _ENV_FILE.exists():
        return ""
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def apply_embed_settings() -> None:
    api_key = get_api_key()
    if api_key:
        model_name = os.getenv("DASHSCOPE_EMBED_MODEL", "text-embedding-v2")
        print(f"使用 DashScopeEmbedding: {model_name}")
        Settings.embed_model = DashScopeEmbedding(model_name=model_name, api_key=api_key)
    else:
        print("未配置 DASHSCOPE_API_KEY：使用 MockEmbedding。")
        Settings.embed_model = MockEmbedding(embed_dim=1536)
    # QueryFusionRetriever 初始化会解析 LLM；本示例 num_queries=1 不扩写查询，仍提供一个可实例化的 LLM。
    Settings.llm = MockLLM()


def token_pattern_zh_en() -> str:
    """兼顾中英字面量匹配（教学用）。"""
    return r"(?u)(?:[\u4e00-\u9fff]|[a-zA-Z]+|\d+)"


def build_documents() -> list[Document]:
    return [
        Document(
            text="SKU-EARCASE 耳塞收纳盒支持抗压，不含耳机本体。",
            metadata={"tag": "accessory"},
        ),
        Document(
            text="这款蓝牙耳机强调「通勤降噪」与长续航，适合地铁场景。",
            metadata={"tag": "headphone"},
        ),
        Document(
            text="通用说明：商品页面可能出现蓝牙、降噪等字样，但不一定同时适用于键盘类。",
            metadata={"tag": "note"},
        ),
        Document(
            text="机械键盘采用 Gasket 结构，打字声更闷，不一定适合开放办公。",
            metadata={"tag": "keyboard"},
        ),
    ]


def short_line(text: str, limit: int = 76) -> str:
    t = " ".join(text.split())
    return t if len(t) <= limit else t[:limit] + "…"


def main() -> None:
    apply_embed_settings()
    splitter = SentenceSplitter(chunk_size=90, chunk_overlap=14)
    documents = build_documents()
    nodes = splitter.get_nodes_from_documents(documents)

    index = VectorStoreIndex(nodes)
    vector_r = index.as_retriever(similarity_top_k=4)
    bm25_r = BM25Retriever.from_defaults(
        nodes=nodes,
        similarity_top_k=4,
        skip_stemming=True,
        token_pattern=token_pattern_zh_en(),
    )

    fusion = QueryFusionRetriever(
        [vector_r, bm25_r],
        mode=FUSION_MODES.RECIPROCAL_RANK,
        similarity_top_k=4,
        num_queries=1,
        use_async=False,
    )

    query = "蓝牙 降噪 耳机"
    print(f"查询: {query}\n")

    print("仅向量:")
    for i, n in enumerate(vector_r.retrieve(query), start=1):
        print(f"  [{i}] {short_line(n.node.get_content())}")

    print("\n仅 BM25:")
    for i, n in enumerate(bm25_r.retrieve(query), start=1):
        print(f"  [{i}] {short_line(n.node.get_content())}")

    print("\nRRF 混合后:")
    fused = fusion.retrieve(query)
    for i, n in enumerate(fused, start=1):
        score = n.score
        score_txt = "n/a" if score is None else f"{score:.4f}"
        print(f"  [{i}] score={score_txt}  {short_line(n.node.get_content())}")


if __name__ == "__main__":
    main()
