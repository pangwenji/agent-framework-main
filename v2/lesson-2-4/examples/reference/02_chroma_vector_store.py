"""
知识点：Chroma 向量库 — 嵌入式持久化存储，适合本地 Demo 与中小型集合。

运行（在 lesson-2-4 目录）：
  uv run python examples/reference/02_chroma_vector_store.py

数据目录：examples/data/chroma_lesson24（首次运行自动创建；脚本会删除同名集合并重建，便于重复执行）。
"""

from __future__ import annotations

import os
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from llama_index.core import Document, MockEmbedding, Settings, StorageContext, VectorStoreIndex
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _ROOT / ".env"
load_dotenv(_ENV_FILE)

_DATA_DIR = Path(__file__).resolve().parents[1] / "data"
_CHROMA_DIR = _DATA_DIR / "chroma_lesson24"
_COLLECTION = "lesson24_products"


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
    print("未配置 DASHSCOPE_API_KEY：使用 MockEmbedding 离线演示 Chroma 写入流程。")
    Settings.embed_model = MockEmbedding(embed_dim=1536)


def build_documents() -> list[Document]:
    return [
        Document(
            text="机械键盘 K8 支持三模连接，含蓝牙与 2.4G，适合移动办公。",
            metadata={"category": "keyboard"},
        ),
        Document(
            text="静音鼠标 M2 为蓝牙双模，侧键可编程，电池续航约三个月。",
            metadata={"category": "mouse"},
        ),
        Document(
            text="开放式耳机 OpenAir 不适合主动降噪场景，更适合室内通话。",
            metadata={"category": "audio"},
        ),
    ]


def recreate_chroma_collection():
    _DATA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(_CHROMA_DIR))
    try:
        client.delete_collection(_COLLECTION)
    except Exception:
        pass
    collection = client.create_collection(_COLLECTION)
    return ChromaVectorStore(chroma_collection=collection)


def main() -> None:
    apply_embed_settings()

    vector_store = recreate_chroma_collection()
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    splitter = SentenceSplitter(chunk_size=96, chunk_overlap=16)

    documents = build_documents()
    index = VectorStoreIndex.from_documents(
        documents,
        storage_context=storage_context,
        transformations=[splitter],
    )

    retriever = index.as_retriever(similarity_top_k=2)
    query = "我想找能蓝牙连接的办公键盘"
    nodes = retriever.retrieve(query)

    print("Chroma 路径:", _CHROMA_DIR.resolve())
    print(f"查询: {query}\n召回:")
    for rank, n in enumerate(nodes, start=1):
        score = n.score
        score_txt = "n/a" if score is None else f"{score:.4f}"
        text = n.node.get_content()
        preview = text if len(text) <= 120 else text[:120] + "…"
        print(f"  [{rank}] score={score_txt}\n      {preview}")


if __name__ == "__main__":
    main()
