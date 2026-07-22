#!/usr/bin/env python3
"""Generate examples/reference/01.ipynb for lesson-3-2 (integrated, beginner-friendly)."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent / "01.ipynb"

BOOTSTRAP = """import sys
from pathlib import Path


def lesson_3_2_root() -> Path:
    \"\"\"定位 lesson-3-2 根目录（含 pyproject.toml）。\"\"\"
    p = Path.cwd().resolve()
    if (p / "pyproject.toml").exists() and p.name == "lesson-3-2":
        return p
    if p.name == "reference" and (p.parent.parent / "pyproject.toml").exists():
        if p.parent.parent.name == "lesson-3-2":
            return p.parent.parent
    return p


def _bootstrap_env() -> Path:
    root = lesson_3_2_root()
    ref = root / "examples" / "reference"
    if str(ref) not in sys.path:
        sys.path.insert(0, str(ref))
    return root


_ROOT = _bootstrap_env()
"""


def _src(text: str) -> list[str]:
    if not text:
        return []
    lines = text.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return lines


def _md(text: str) -> dict:
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:12], "metadata": {}, "source": _src(text)}


def _code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": uuid.uuid4().hex[:12],
        "metadata": {},
        "outputs": [],
        "source": _src(text),
    }


TITLE_MD = """# LangGraph 状态机（零基础友好版）

本 Notebook 把 **`课件-LangGraph状态机.md`** 和参考脚本 **`01`～`06`** 合成 **一条路跑通**：从上往下逐个运行代码格即可（也可一次 Run All）。

**对应**：《LangGraph状态机》· Part 3 · Agent 入门。

---

## 你可能没写过 LangGraph，也没关系

**LangGraph** 可以先用一句话理解：

> 把 Agent 的「多步流程」画成一张 **流程图**：每个方框是一个 **节点（node）**，箭头是 **边（edge）**，整张图共享一块 **状态（State）** 白板。

和 lesson-3-1 手写 `while + bind_tools` 的关系：

| 写法 | 适合什么时候 |
|------|----------------|
| 手写循环 | 步骤少、逻辑简单 |
| **LangGraph 状态图** | 要分支、要循环、要暂停等人审批、要断点续跑 |

| 节 | 你在做什么 | 类比（帮助记） |
|----|------------|----------------|
| ① StateGraph | 声明 State + 节点 + 边，再 compile | 画流程图再「开机运行」 |
| ② 节点与边 | 固定顺序走三步 | 流水线传送带 |
| ③ 条件分支 | 根据分数走不同路 | 路口看红绿灯 |
| ④ 循环 | 同一节点反复执行直到够次数 | 洗衣服甩干重复 3 次 |
| ⑤ 断点续跑 | 存盘、关机、下次接着跑 | 游戏存档 |
| ⑥ 人机协作 | 流程暂停，等人点「通过」 | 发版前必须组长签字 |

---

## 运行前准备（终端做一次）

```bash
cd lesson-3-2
uv sync
```

- **不需要 API Key**：本课全是纯 Python 节点，不调大模型。
- **插图路径**：`../../assets/diagrams/…`（请用整个 `lesson-3-2` 工程打开 Notebook）。
- **建议先跑「环境」格**；后面每节代码格也可单独运行（已内置路径引导）。
"""

OVERVIEW_MD = """## 总览：从「手写 while」到「画出来的状态图」

![StateGraph](../../assets/diagrams/01-state-graph.svg)

上节课（3-1）Agent 的核心是：**模型决定要不要调工具**。当还要 **及格/不及格分两路**、**重复试 3 次**、**发布前等人点通过**，用 `while` 会越来越难读——LangGraph 让你 **把流程画出来**。
"""

ENV_MD = """## 环境准备（建议先跑这一格）

作用：找到 **`lesson-3-2`** 根目录，并把 `examples/reference` 加入路径（以便 `from _common import ...`）。

若后面报 **`No module named '_common'`**：回到本格重跑。
"""

ENV_CODE = (
    BOOTSTRAP
    + """print("课程根目录 _ROOT =", _ROOT.resolve())
print("参考代码目录 =", (_ROOT / "examples/reference").resolve())
print("（本课无需 API Key，可直接跑后面各节）")
"""
)

SEC1_MD = """---

## 1. StateGraph：最小可运行图

![StateGraph](../../assets/diagrams/01-state-graph.svg)

### 这一节在讲什么

- **State**：全流程共享的数据，本例用 `log` 列表记录经过哪些节点。
- **Node**：普通 Python 函数，**只返回要改的字段**（不是返回整个 State）。
- **compile()**：把「画好的图」变成能 `invoke()` 的应用（**不能跳过**）。

### 下一格代码会做什么

建一条直线：`START → ingest → summarize → END`，打印最终 `log`。

### 怎么读输出

- `log = 收到任务 -> 共 1 步后汇总` 表示两个节点各贡献了一条记录。

对照脚本：`01_state_graph.py`。
"""

SEC1_CODE = (
    BOOTSTRAP
    + """import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    log: Annotated[list[str], operator.add]


def ingest(state: State) -> dict:
    return {"log": ["收到任务"]}


def summarize(state: State) -> dict:
    return {"log": [f"共 {len(state['log'])} 步后汇总"]}


graph = StateGraph(State)
graph.add_node("ingest", ingest)
graph.add_node("summarize", summarize)
graph.add_edge(START, "ingest")
graph.add_edge("ingest", "summarize")
graph.add_edge("summarize", END)
app = graph.compile()

print("【StateGraph】START -> ingest -> summarize -> END\\n")
result = app.invoke({"log": []})
print_log(result, label="最终")
"""
)

SEC2_MD = """---

## 2. 节点与边：固定流水线

![节点与边](../../assets/diagrams/02-nodes-edges.svg)

### 这一节在讲什么

- **add_node("名字", 函数)**：往图上挂一个工序。
- **add_edge("甲", "乙")**：无条件从甲走到乙。
- **START / END**：图的入口和出口（框架提供的特殊节点）。

### 下一格代码会做什么

三步 DAG：`parse → enrich → format`，同时演示 `value` 字段被逐步改写。

### 怎么读输出

- `log` 里依次出现 parse / enrich / format。
- `value` 从 10 变 15（enrich 加了 5）。

对照脚本：`02_nodes_edges.py`。
"""

SEC2_CODE = (
    BOOTSTRAP
    + """import operator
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


graph = StateGraph(State)
graph.add_node("parse", parse)
graph.add_node("enrich", enrich)
graph.add_node("format", format_out)
graph.add_edge(START, "parse")
graph.add_edge("parse", "enrich")
graph.add_edge("enrich", "format")
graph.add_edge("format", END)
app = graph.compile()

print("【节点与边】parse -> enrich -> format\\n")
result = app.invoke({"log": [], "value": 0})
print_log(result, label="最终")
print("  value =", result["value"])
"""
)

SEC3_MD = """---

## 3. 条件分支：一条路变两条

![条件分支](../../assets/diagrams/03-conditional-branch.svg)

### 这一节在讲什么

- **add_conditional_edges**：从一个节点出来，**走哪条边由函数决定**。
- 本例：`score >= 60` 走 `pass`，否则走 `retry`。

### 下一格代码会做什么

用 `score=75` 和 `score=45` 各跑一遍，看 `log` 最后一格是「发证书」还是「安排补考」。

### 怎么读输出

- 两次输入，**路径不同**，所以 `log` 结尾不同。

对照脚本：`03_conditional_branch.py`。
"""

SEC3_CODE = (
    BOOTSTRAP
    + """import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    score: int


def grade(state: State) -> dict:
    return {"log": [f"阅卷 score={state['score']}"]}


def pass_node(state: State) -> dict:
    return {"log": ["及格：发证书"]}


def retry_node(state: State) -> dict:
    return {"log": ["不及格：安排补考"]}


def route_after_grade(state: State) -> Literal["pass", "retry"]:
    return "pass" if state["score"] >= 60 else "retry"


graph = StateGraph(State)
graph.add_node("grade", grade)
graph.add_node("pass", pass_node)
graph.add_node("retry", retry_node)
graph.add_edge(START, "grade")
graph.add_conditional_edges("grade", route_after_grade, {"pass": "pass", "retry": "retry"})
graph.add_edge("pass", END)
graph.add_edge("retry", END)
app = graph.compile()

for score in (75, 45):
    print(f"\\n--- 输入 score={score} ---")
    result = app.invoke({"log": [], "score": score})
    print_log(result, label="最终")
"""
)

SEC4_MD = """---

## 4. 循环：条件边指回自己

![循环](../../assets/diagrams/04-loop.svg)

### 这一节在讲什么

- 条件边的目标可以是 **之前的节点**，形成环。
- 本例：`work` 跑完看 `round`，未满 3 次就再回到 `work`。
- **一定要有退出条件**，否则会一直转（框架也有 recursion limit 兜底）。

### 下一格代码会做什么

`max_rounds=3`，看 `log` 里出现「第 1/2/3 轮处理」。

### 怎么读输出

- `round = 3` 且 log 有三条「第 N 轮」说明循环正常结束。

对照脚本：`04_loop.py`。
"""

SEC4_CODE = (
    BOOTSTRAP
    + """import operator
from typing import Annotated, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from _common import print_log


class State(TypedDict):
    log: Annotated[list[str], operator.add]
    round: int
    max_rounds: int


def work(state: State) -> dict:
    n = state["round"] + 1
    return {"log": [f"第 {n} 轮处理"], "round": n}


def should_continue(state: State) -> Literal["loop", "done"]:
    if state["round"] >= state["max_rounds"]:
        return "done"
    return "loop"


graph = StateGraph(State)
graph.add_node("work", work)
graph.add_edge(START, "work")
graph.add_conditional_edges("work", should_continue, {"loop": "work", "done": END})
app = graph.compile()

print("【循环】work 自环，满 3 轮结束\\n")
result = app.invoke({"log": [], "round": 0, "max_rounds": 3})
print_log(result, label="最终")
print("  round =", result["round"])
"""
)

SEC5_MD = """---

## 5. 断点续跑：存档与读档

![断点续跑](../../assets/diagrams/05-checkpoint.svg)

### 这一节在讲什么

- **InMemorySaver**：在内存里给每个 `thread_id` 存快照（教学用；生产要换数据库）。
- **interrupt_before=["step_two"]**：执行完 `step_one` 后 **自动暂停**，不进入 `step_two`。
- **invoke(None, config)**：从上次暂停处 **接着跑**。

### 下一格代码会做什么

1. 第一次 `invoke`：只完成 step_one，打印 `next=('step_two',)`。
2. 第二次 `invoke(None)`：补跑 step_two。

### 怎么读输出

- 第一次 `log` 只有「步骤 1」；第二次才有「步骤 1 -> 步骤 2」。

对照脚本：`05_checkpoint_resume.py`。
"""

SEC5_CODE = (
    BOOTSTRAP
    + """import operator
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


graph = StateGraph(State)
graph.add_node("step_one", step_one)
graph.add_node("step_two", step_two)
graph.add_edge(START, "step_one")
graph.add_edge("step_one", "step_two")
graph.add_edge("step_two", END)
app = graph.compile(checkpointer=InMemorySaver(), interrupt_before=["step_two"])

config = thread_config("lesson-3-2-checkpoint-demo")

print("【断点续跑】第 1 次：跑完 step_one 后暂停\\n")
app.invoke({"log": [], "step": 0}, config)
snap = app.get_state(config)
print_log(snap.values, label="checkpoint 快照")
print("  next 待执行节点:", snap.next)

print("\\n第 2 次 invoke(None)：续跑 step_two\\n")
result = app.invoke(None, config)
print_log(result, label="续跑后最终")
print("  step =", result["step"])
"""
)

SEC6_MD = """---

## 6. 人机协作：等人点「通过」

![人机协作](../../assets/diagrams/06-human-in-loop.svg)

### 这一节在讲什么

- 节点里调用 **interrupt(要展示给人的信息)** → 图 **暂停**。
- 人做决定后：**invoke(Command(resume=True), config)** → 从暂停处继续。
- **必须开 checkpointer**；且 resume 后该节点会 **从头再执行一次**（interrupt 第二次才拿到人的输入）。

### 下一格代码会做什么

1. 第一次跑到 `human_review` 暂停，打印 `next` 和草稿内容。
2. 模拟人点通过，`Command(resume=True)` 后发布。

### 怎么读输出

- 第一次 `log` 只有「生成草稿」；第二次才有「人工通过 -> 已发布」。

对照脚本：`06_human_in_loop.py`。
"""

SEC6_CODE = (
    BOOTSTRAP
    + """import operator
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
    approved = interrupt(
        {
            "action": "请人工审批",
            "draft": state["draft"],
            "hint": "Command(resume=True) 通过，False 驳回",
        }
    )
    if approved:
        return {"log": ["人工通过"], "published": True}
    return {"log": ["人工驳回"], "published": False}


def publish(state: State) -> dict:
    return {"log": [f"已发布: {state['draft'][:20]}..."]}


graph = StateGraph(State)
graph.add_node("draft", draft_node)
graph.add_node("human_review", human_review)
graph.add_node("publish", publish)
graph.add_edge(START, "draft")
graph.add_edge("draft", "human_review")
graph.add_edge("human_review", "publish")
graph.add_edge("publish", END)
app = graph.compile(checkpointer=InMemorySaver())

config = thread_config("lesson-3-2-hitl-demo")

print("【人机协作】第 1 次：在 human_review 处暂停\\n")
app.invoke({"log": [], "draft": "", "published": False}, config)
snap = app.get_state(config)
print("  待办 next:", snap.next)
print_log(snap.values, label="暂停时")

print("\\n第 2 次：Command(resume=True) 人工通过\\n")
result = app.invoke(Command(resume=True), config)
print_log(result, label="续跑后最终")
print("  published =", result.get("published"))
"""
)

FAQ_MD = """---

## 常见问题（小白版）

1. **compile 是什么？**  
   把「画好的图」检查一遍并生成可执行程序；没 compile 就不能 `invoke`。

2. **节点函数要 return 整个 State 吗？**  
   不用，只 return 你改动的字段，例如 `{"log": ["一步"]}`。

3. **thread_id 是什么？**  
   像游戏存档槽位名字；同一 `thread_id` 的 checkpoint 会接在一起。

4. **interrupt 后怎么继续？**  
   `app.invoke(Command(resume=你的决定), config)`。

5. **和 lesson-3-1 冲突吗？**  
   不冲突。简单 Agent 可手写循环；复杂流程用 LangGraph。

---

## 练习

见 `examples/exercises/` · 讲师答案 `examples/exercises/练习参考.md`。
"""


def build_notebook() -> dict:
    cells = [
        _md(TITLE_MD),
        _md(OVERVIEW_MD),
        _md(ENV_MD),
        _code(ENV_CODE),
        _md(SEC1_MD),
        _code(SEC1_CODE),
        _md(SEC2_MD),
        _code(SEC2_CODE),
        _md(SEC3_MD),
        _code(SEC3_CODE),
        _md(SEC4_MD),
        _code(SEC4_CODE),
        _md(SEC5_MD),
        _code(SEC5_CODE),
        _md(SEC6_MD),
        _code(SEC6_CODE),
        _md(FAQ_MD),
    ]
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> None:
    nb = build_notebook()
    OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(nb['cells'])} cells)")


if __name__ == "__main__":
    main()
