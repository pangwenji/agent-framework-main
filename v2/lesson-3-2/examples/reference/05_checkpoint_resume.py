"""
知识点：断点续跑 — InMemorySaver + thread_id 保存/恢复执行。

运行（在 lesson-3-2 目录）：
  uv run python examples/reference/05_checkpoint_resume.py
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from _common import print_log, thread_config


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    step: int


def step_one(state: State) -> dict:
    return {"log": ["步骤 1 完成"], "step": 1}


def step_two(state: State) -> dict:
    return {"log": ["步骤 2 完成"], "step": 2}


def build_app():
    graph = StateGraph(State)
    graph.add_node("step_one", step_one)
    graph.add_node("step_two", step_two)
    graph.add_edge(START, "step_one")
    graph.add_edge("step_one", "step_two")
    graph.add_edge("step_two", END)
    checkpointer = InMemorySaver()
    return graph.compile(checkpointer=checkpointer, interrupt_before=["step_two"])


def main() -> None:
    app = build_app()
    config = thread_config("lesson-3-2-checkpoint-demo")

    print("【断点续跑】第 1 次 invoke：interrupt_before step_two，执行完 step_one 后暂停\n")
    app.invoke({"log": [], "step": 0}, config)
    snap = app.get_state(config)
    print_log(snap.values, label="checkpoint 快照")
    print("  next 待执行节点:", snap.next)

    print("\n第 2 次 invoke(None)：从 checkpoint 继续执行 step_two\n")
    result = app.invoke(None, config)
    print_log(result, label="续跑后最终")
    print("  step =", result["step"])


if __name__ == "__main__":
    main()
