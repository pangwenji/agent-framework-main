"""
知识点：节点与边 — add_node / add_edge 描述固定拓扑。

运行（在 lesson-3-2 目录）：
  uv run python examples/reference/02_nodes_edges.py
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    value: int


def parse(state: State) -> dict:
    return {"log": ["parse"], "value": 10}


def enrich(state: State) -> dict:
    return {"log": ["enrich"], "value": state["value"] + 5}


def format_out(state: State) -> dict:
    return {"log": [f"format(value={state['value']})"]}


def build_app():
    graph = StateGraph(State)
    graph.add_node("parse", parse)
    graph.add_node("enrich", enrich)
    graph.add_node("format", format_out)
    graph.add_edge(START, "parse")
    graph.add_edge("parse", "enrich")
    graph.add_edge("enrich", "format")
    graph.add_edge("format", END)
    return graph.compile()


def main() -> None:
    app = build_app()
    print("【节点与边】DAG：parse -> enrich -> format\n")
    result = app.invoke({"log": [], "value": 0})
    print_log(result, label="最终")
    print("  value =", result["value"])


if __name__ == "__main__":
    main()
