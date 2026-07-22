"""
知识点：FAISS — Facebook AI 相似检索库，适合内存态、追求速度的平面索引演示。

运行（在 lesson-2-4 目录）：
  uv run python examples/reference/03_faiss_vector_store.py

说明：示例使用 IndexFlatL2（精确、无训练）；数据量大时常换 IVF、HNSW 等结构，本节不展开。
"""

from __future__ import annotations

import os
from pathlib import Path

import faiss
from dotenv import load_dotenv
from llama_index.core import Document, MockEmbedding, Settings, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.vector_stores.faiss import FaissVectorStore

_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _ROOT / ".env"
load_dotenv(_ENV_FILE)


def get_api_key() -> str:
    if not _ENV_FILE.exists():
        return ""
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def apply_embed_settings() -> int:
    api_key = get_api_key()
    if api_key:
        model_name = os.getenv("DASHSCOPE_EMBED_MODEL", "text-embedding-v2")
        print(f"使用 DashScopeEmbedding: {model_name}")
        model = DashScopeEmbedding(model_name=model_name, api_key=api_key)
        Settings.embed_model = model
        dim = len(model.get_query_embedding("ping"))
        return dim
    print("未配置 DASHSCOPE_API_KEY：使用 MockEmbedding(dim=1536)。")
    Settings.embed_model = MockEmbedding(embed_dim=1536)
    return 1536


def build_documents() -> list[Document]:
    return [
        Document(text="型号 PN-65W 的氮化镓充电头支持笔记本与手机同时充电。"),
        Document(text="人体工学椅 Pro 系列强调腰托与透气性，适合久坐人群。"),
        Document(text="27 寸显示器支持 HDR400，适合影音与轻度剪辑。"),
    ]


def main() -> None:
    dim = apply_embed_settings()
    faiss_index = faiss.IndexFlatL2(dim)
    vector_store = FaissVectorStore(faiss_index=faiss_index)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    splitter = SentenceSplitter(chunk_size=88, chunk_overlap=12)

    index = VectorStoreIndex.from_documents(
        build_documents(),
        storage_context=storage_context,
        transformations=[splitter],
    )

    retriever = index.as_retriever(similarity_top_k=2)
    query = "长时间坐着办公，椅子怎么选？"
    nodes = retriever.retrieve(query)

    print(f"FAISS IndexFlatL2 维度: {dim}")
    print(f"查询: {query}\n召回:")
    for rank, n in enumerate(nodes, start=1):
        score = n.score
        score_txt = "n/a" if score is None else f"{score:.4f}"
        text = n.node.get_content()
        print(f"  [{rank}] score={score_txt}\n      {text}")


if __name__ == "__main__":
    main()
