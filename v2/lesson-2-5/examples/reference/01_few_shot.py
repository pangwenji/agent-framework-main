"""
知识点：Few-shot — 用少量「输入 → 输出」示例对齐格式与决策边界。

运行（在 lesson-2-5 目录）：
  uv run python examples/reference/01_few_shot.py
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


def build_zero_shot_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是情感分类器，只输出三个标签之一：正面 / 中性 / 负面。不要解释。",
            ),
            ("human", "{text}"),
        ],
    )


def build_few_shot_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是情感分类器，只输出三个标签之一：正面 / 中性 / 负面。不要解释。",
            ),
            ("human", "这个快递慢死了，但包装还行。"),
            ("ai", "中性"),
            ("human", "客服五分钟就帮我改好了地址，效率很高。"),
            ("ai", "正面"),
            ("human", "{text}"),
        ],
    )


def main() -> None:
    sample = "这个快递慢死了，但包装还行。"

    z = build_zero_shot_prompt()
    f = build_few_shot_prompt()
    print("=== Zero-shot 组装预览 ===")
    print(z.format(text=sample))
    print("\n=== Few-shot 组装预览（含 2 条示范）===")
    print(f.format(text=sample))

    key = get_api_key()
    if not key:
        print("\n未配置 DASHSCOPE_API_KEY：仅展示 Prompt 结构，不调用模型。")
        return

    llm = ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
    )
    chain_z = z | llm
    chain_f = f | llm
    print("\n=== Zero-shot 模型输出 ===")
    print((chain_z.invoke({"text": sample})).content)
    print("\n=== Few-shot 模型输出 ===")
    print((chain_f.invoke({"text": sample})).content)


if __name__ == "__main__":
    main()
