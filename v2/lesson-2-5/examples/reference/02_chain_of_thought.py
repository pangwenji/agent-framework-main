"""
知识点：把多步任务拆成可验证的中间结果。

运行（在 lesson-2-5 目录）：
  uv run python examples/reference/02_chain_of_thought.py
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate

_ROOT = Path(__file__).resolve().parents[2]
_ENV = _ROOT / ".env"
load_dotenv(_ENV)


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def main() -> None:
    question = (
        "商店促销：第一件原价 80 元，第二件半价；若买 3 件，实付多少元？"
        "只考虑整数价格。"
    )

    direct = ChatPromptTemplate.from_messages(
        [
            ("system", "你负责算术应用题，直接给出最终答案数字，不要过程。"),
            ("human", "{q}"),
        ],
    )
    verifiable = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你负责算术应用题。只列出可复核的条件与算式，"
                "不展开其他内部推理。最后一行以「最终答案：」开头。",
            ),
            ("human", "{q}"),
        ],
    )

    print("=== Direct Prompt ===\n", direct.format(q=question))
    print("\n=== 可验证中间结果 Prompt ===\n", verifiable.format(q=question))

    key = get_api_key()
    if not key:
        print("\n未配置 DASHSCOPE_API_KEY：不调用模型。")
        return

    llm = ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
    )
    print("\n--- Direct 回答 ---")
    print((direct | llm).invoke({"q": question}).content)
    print("\n--- 可验证回答 ---")
    print((verifiable | llm).invoke({"q": question}).content)


if __name__ == "__main__":
    main()
