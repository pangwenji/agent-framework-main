"""
知识点：检索优化 — top_k、MMR（最大边际相关性）、相似度阈值后处理。

运行（在 lesson-2-4 目录）：
  uv run python examples/reference/04_retrieval_tuning.py

说明：MMR 通过 LlamaIndex SimpleVectorStore 的内置实现打开；它会在「与查询相关」
与「结果彼此有差异」之间折中，减轻前几名彼此太像的问题。
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from llama_index.core import Document, MockEmbedding, Settings, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.postprocessor import SimilarityPostprocessor
from llama_index.core.schema import QueryBundle
from llama_index.core.vector_stores.types import VectorStoreQueryMode
from llama_index.embeddings.dashscope import DashScopeEmbedding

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
        return
    print("未配置 DASHSCOPE_API_KEY：使用 MockEmbedding。")
    Settings.embed_model = MockEmbedding(embed_dim=1536)


def build_documents() -> list[Document]:
    return [
        Document(text="蓝牙键盘轻薄便携，适合移动办公与咖啡场景。"),
        Document(text="另一款蓝牙键盘更强调打字手感，键程更长。"),
        Document(text="蓝牙耳机主打降噪通勤，与键盘无关。"),
        Document(text="显示器支架可调节高度，改善颈椎压力。"),
    ]


def short_line(text: str, limit: int = 72) -> str:
    t = " ".join(text.split())
    return t if len(t) <= limit else t[:limit] + "…"


def print_hits(title: str, nodes) -> None:
    print(f"\n--- {title} ---")
    if not nodes:
        print("  (无)")
        return
    for rank, n in enumerate(nodes, start=1):
        score = n.score
        score_txt = "n/a" if score is None else f"{score:.4f}"
        print(f"  [{rank}] score={score_txt}  {short_line(n.node.get_content())}")


def main() -> None:
    apply_embed_settings()
    splitter = SentenceSplitter(chunk_size=80, chunk_overlap=12)
    index = VectorStoreIndex.from_documents(
        build_documents(),
        transformations=[splitter],
    )

    query = "蓝牙键盘有什么区别？"
    bundle = QueryBundle(query_str=query)

    r_small = index.as_retriever(similarity_top_k=2)
    r_large = index.as_retriever(similarity_top_k=4)
    print_hits("top_k=2", r_small.retrieve(query))
    print_hits("top_k=4", r_large.retrieve(query))

    r_mmr = index.as_retriever(
        similarity_top_k=3,
        vector_store_query_mode=VectorStoreQueryMode.MMR,
        vector_store_kwargs={"mmr_threshold": 0.6},
    )
    print_hits("MMR (threshold=0.6, top 3)", r_mmr.retrieve(query))

    raw_nodes = r_large.retrieve(query)
    post = SimilarityPostprocessor(similarity_cutoff=0.15)
    filtered = post.postprocess_nodes(raw_nodes, query_bundle=bundle)
    print_hits("相似度阈值后处理（在 top_k=4 结果上做过滤）", filtered)
    print(
        "\n提示：不同向量库返回的 score 可能是「相似度」或「距离」，调阈值前要确认方向；"
        "本示例用较小阈值演示过滤形态，实战请结合你自己的 score 分布再标定。",
    )


if __name__ == "__main__":
    main()
