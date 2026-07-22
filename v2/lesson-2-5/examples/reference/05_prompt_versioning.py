"""
知识点：提示词版本管理 — 将 system 提示存文件（v1 / v2），代码只负责加载与评测对比。

运行（在 lesson-2-5 目录）：
  uv run python examples/reference/05_prompt_versioning.py
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate

_ROOT = Path(__file__).resolve().parents[2]
_ENV = _ROOT / ".env"
_PROMPTS_DIR = _ROOT / "examples" / "prompts"
load_dotenv(_ENV)


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def load_customer_reply_prompt(version: str) -> str:
    path = _PROMPTS_DIR / f"customer_reply_{version}.txt"
    return path.read_text(encoding="utf-8").strip()


def main() -> None:
    user_msg = "东西收到了，但是少了一个数据线，你们怎么发的货？我很生气。"

    print("=== v1 文件内容预览 ===\n")
    print(load_customer_reply_prompt("v1"))
    print("\n=== v2 文件内容预览 ===\n")
    print(load_customer_reply_prompt("v2"))

    tpl = ChatPromptTemplate.from_messages(
        [("system", "{system}"), ("human", "{user}")],
    )

    key = get_api_key()
    if not key:
        print("\n未配置 DASHSCOPE_API_KEY：不调用模型。可把版本文件接入 CI 做回归。")
        return

    llm = ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0.3,
        api_key=key,
    )
    chain = tpl | llm

    for ver in ("v1", "v2"):
        system = load_customer_reply_prompt(ver)
        out = chain.invoke({"system": system, "user": user_msg})
        print(f"\n--- 使用 {ver} 的模型回复 ---")
        print(out.content)


if __name__ == "__main__":
    main()
