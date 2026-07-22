"""
知识点：框架对比 — 概念表（无 API 调用）。

运行（在 lesson-3-1 目录）：
  uv run python examples/reference/04_framework_compare.py
"""

from __future__ import annotations

FRAMEWORK_ROWS: list[tuple[str, str, str, str]] = [
    ("LangChain / LangGraph", "LCEL、工具、图编排", "create_agent、状态图 Agent", "本课主框架"),
    ("LlamaIndex", "RAG、索引、数据框架", "Workflow、FunctionAgent", "lesson-2-3 / 2-4"),
    ("AutoGen", "多 Agent 对话", "角色、群聊编排", "概念了解"),
    ("CrewAI", "角色 + 任务流水线", "多 Agent 分工", "概念了解"),
    ("原生 SDK + 自写循环", "最轻、最可控", "自己解析 tool_calls", "小工具/教学"),
]


def print_framework_table() -> None:
    cols = ("框架", "擅长", "Agent 能力", "本课程")
    widths = (24, 20, 24, 14)
    header = " | ".join(h.ljust(w) for h, w in zip(cols, widths))
    print("AI Agent 相关框架对比（课堂记忆版）\n")
    print(header)
    print("-" * len(header))
    for row in FRAMEWORK_ROWS:
        print(" | ".join(cell.ljust(w) for cell, w in zip(row, widths)))
    print(
        "\n选型提示：固定流程优先 Chain；要工具与多轮用 Agent；"
        "重度 RAG 可 LlamaIndex + LangChain 工具层组合。"
    )


def main() -> None:
    print_framework_table()


if __name__ == "__main__":
    main()
