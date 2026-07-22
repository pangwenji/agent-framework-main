"""
知识点：人机协作 — interrupt() 暂停，Command(resume=...) 由人确认后继续。

运行（在 lesson-3-2 目录）：
  uv run python examples/reference/06_human_in_loop.py
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from _common import print_log, thread_config


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    draft: str
    published: bool


def draft_node(state: State) -> dict:
    return {"log": ["生成草稿"], "draft": state.get("draft") or "【草稿】新产品发布公告 v0.1"}


def human_review(state: State) -> dict:
    """第一次执行到 interrupt 会暂停；resume 后从本节点开头重跑，此时 interrupt 返回 resume 值。"""
    approved = interrupt(
        {
            "action": "请人工审批",
            "draft": state["draft"],
            "hint": "传入 Command(resume=True) 发布，False 驳回",
        }
    )
    if approved:
        return {"log": ["人工通过"], "published": True}
    return {"log": ["人工驳回"], "published": False}


def publish(state: State) -> dict:
    return {"log": [f"已发布: {state['draft'][:20]}..."]}


def build_app():
    graph = StateGraph(State)
    graph.add_node("draft", draft_node)
    graph.add_node("human_review", human_review)
    graph.add_node("publish", publish)
    graph.add_edge(START, "draft")
    graph.add_edge("draft", "human_review")
    graph.add_edge("human_review", "publish")
    graph.add_edge("publish", END)
    return graph.compile(checkpointer=InMemorySaver())


def main() -> None:
    app = build_app()
    config = thread_config("lesson-3-2-hitl-demo")

    print("【人机协作】第 1 次 invoke：在 human_review 的 interrupt 处暂停\n")
    result = app.invoke({"log": [], "draft": "", "published": False}, config)
    if result.get("__interrupt__"):
        payload = result["__interrupt__"]
        print("  interrupt 载荷:", payload)
    snap = app.get_state(config)
    print("  待办 next:", snap.next)
    print_log(snap.values, label="暂停时状态")

    print("\n第 2 次：Command(resume=True) 模拟人工点击「通过」\n")
    result = app.invoke(Command(resume=True), config)
    print_log(result, label="续跑后最终")
    print("  published =", result.get("published"))


if __name__ == "__main__":
    main()
