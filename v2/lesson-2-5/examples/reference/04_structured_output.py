"""
知识点：结构化输出 — 用 Pydantic 约束字段类型与范围，`with_structured_output` 解析为对象。

运行（在 lesson-2-5 目录）：
  uv run python examples/reference/04_structured_output.py
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

_ROOT = Path(__file__).resolve().parents[2]
_ENV = _ROOT / ".env"
load_dotenv(_ENV)


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


class TicketSummary(BaseModel):
    """工单摘要 — 教学用 schema。"""

    category: str = Field(description="工单类别，如 账号 / 支付 / 物流 / 其他")
    urgency: int = Field(ge=1, le=5, description="紧急程度 1-5")
    one_line: str = Field(max_length=120, description="一句话摘要")


def main() -> None:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "根据用户描述填充工单摘要，严格遵守 JSON 语义由解析器处理；"
                "category 用简短中文名词。",
            ),
            ("human", "{text}"),
        ],
    )

    raw = "上周五买的显示器，到现在物流还卡在分拣中心，我要改地址但页面改不了。"
    print("原文:", raw)
    print("\n目标 schema:", TicketSummary.model_json_schema())

    key = get_api_key()
    if not key:
        print("\n未配置 DASHSCOPE_API_KEY：不调用结构化解析。")
        print("拼装预览:\n", prompt.format(text=raw))
        return

    llm = ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
    )
    structured = llm.with_structured_output(TicketSummary)
    result: TicketSummary = (prompt | structured).invoke({"text": raw})
    print("\n=== 解析结果 ===")
    print(result.model_dump_json(ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
