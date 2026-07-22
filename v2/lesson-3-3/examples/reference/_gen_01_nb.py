#!/usr/bin/env python3
"""Generate examples/reference/01.ipynb for lesson-3-3."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent / "01.ipynb"

BOOTSTRAP = """import sys
from pathlib import Path


def lesson_3_3_root() -> Path:
    p = Path.cwd().resolve()
    if (p / "pyproject.toml").exists() and p.name == "lesson-3-3":
        return p
    if p.name == "reference" and (p.parent.parent / "pyproject.toml").exists():
        if p.parent.parent.name == "lesson-3-3":
            return p.parent.parent
    return p


def _bootstrap_env() -> Path:
    root = lesson_3_3_root()
    ref = root / "examples" / "reference"
    if str(ref) not in sys.path:
        sys.path.insert(0, str(ref))
    return root


_ROOT = _bootstrap_env()
"""


def _src(t: str) -> list[str]:
    lines = t.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return lines


def _md(t: str) -> dict:
    return {"cell_type": "markdown", "id": uuid.uuid4().hex[:12], "metadata": {}, "source": _src(t)}


def _code(t: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": uuid.uuid4().hex[:12],
        "metadata": {},
        "outputs": [],
        "source": _src(t),
    }


TITLE = """# Agent 实战与练习（零基础友好版）

本 Notebook 整合 **`课件-Agent实战与练习.md`** 与脚本 **`01`～`04`**，从上往下运行即可。

**对应**：《Agent实战与练习》· Part 3 实战课。

---

## 你可能没做过 Agent 项目，也没关系

> 把 lesson-3-1 的 **工具循环** 用到真实场景：查天气、算数、报错、看日志。

| 节 | 做什么 | 类比 |
|----|--------|------|
| ① 天气 Agent | 一个工具查天气 | 语音助手查气象 |
| ② 多工具 | 天气 + 计算器 + 时间 | 全能小助理 |
| ③ 错误处理 | 工具失败不崩 | 快递异常改地址 |
| ④ 调试 | 打印每轮消息 | 开发打 log |

```bash
cd lesson-3-3 && uv sync && cp .env.example .env
```

- **§1–2 无 Key** 可看离线示意；**§3–4 建议配 Key**。
"""

ENV_MD = """## 环境（先跑本格）"""

ENV_CODE = BOOTSTRAP + """print("课程根:", _ROOT.resolve())
print("需 DASHSCOPE_API_KEY 才能跑 §3–4 真实 Agent")
"""

SEC1_MD = """---

## 1. 天气查询 Agent

![天气](../../assets/diagrams/01-weather-agent.svg)

### 讲什么
单工具 `get_weather` + `bind_tools` 循环。

### 读输出
`第 N 轮 → 调用工具` = Action；`Observation` = 工具返回；最后一行 `直接回答` = 最终回复。

对照：`01_weather_agent.py`
"""

SEC1_CODE = BOOTSTRAP + """from langchain_core.tools import tool
from _common import WEATHER_DB, demo_weather_offline, get_api_key, run_agent

@tool
def get_weather(city: str) -> str:
    \"\"\"查询指定城市当前天气。\"\"\"
    city = city.strip()
    return WEATHER_DB.get(city, f"{city}：暂无数据（支持：{', '.join(WEATHER_DB)}）")

q = "杭州今天天气怎么样？"
if not get_api_key():
    demo_weather_offline(q)
else:
    print("用户:", q)
    print("助手:", run_agent(q, [get_weather], max_rounds=6))
"""

SEC2_MD = """---

## 2. 多工具协作

![多工具](../../assets/diagrams/02-multi-tool.svg)

### 讲什么
一次绑定多个工具，模型 **自己决定** 调用顺序，常需多轮。

### 读输出
同一题里先后出现 `get_weather`、`calculator` 等，最后汇总回答。

对照：`02_multi_tool_agent.py`
"""

SEC2_CODE = BOOTSTRAP + """import ast
import operator
from datetime import datetime

from langchain_core.tools import tool
from _common import WEATHER_DB, demo_multi_tool_offline, get_api_key, run_agent

@tool
def get_weather(city: str) -> str:
    return WEATHER_DB.get(city.strip(), f"{city}：暂无")

@tool
def calculator(expression: str) -> str:
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
    def ev(n):
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.BinOp):
            return ops[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError("invalid")
    v = ev(ast.parse(expression, mode="eval").body)
    return str(int(v)) if v == int(v) else str(v)

@tool
def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

q = "先查北京天气，再算 (23*17)+49，最后告诉我现在几点。"
if not get_api_key():
    demo_multi_tool_offline(q)
else:
    tools = [get_weather, calculator, get_current_time]
    print("工具:", [t.name for t in tools])
    print("用户:", q, "\\n")
    print("助手:", run_agent(q, tools, max_rounds=10))
"""

SEC3_MD = """---

## 3. 错误处理

![错误处理](../../assets/diagrams/03-error-handling.svg)

### 讲什么
工具抛错时，应用层捕获，把 **错误文本** 写入 ToolMessage，模型可换参重试。

### 读输出
Observation 里出现 `工具执行失败` 时，看模型下一步是否改城市或换策略。

对照：`03_error_handling.py`
"""

SEC3_CODE = BOOTSTRAP + """from langchain_core.tools import tool
from _common import WEATHER_DB, get_api_key, run_agent

@tool
def get_weather_strict(city: str) -> str:
    city = city.strip()
    if city not in WEATHER_DB:
        raise ValueError(f"不支持的城市: {city}")
    return WEATHER_DB[city]

if not get_api_key():
    print("未配置 Key：请配置后运行。离线要点：异常应变成 Observation 文本回填。")
else:
    print("--- safe_tools=True：火星市失败后可改杭州 ---\\n")
    ans = run_agent(
        "火星市天气如何？若失败请换杭州。",
        [get_weather_strict],
        max_rounds=6,
        safe_tools=True,
    )
    print("助手:", ans)
"""

SEC4_MD = """---

## 4. 调试技巧

![调试](../../assets/diagrams/04-debugging.svg)

### 讲什么
`verbose=debug` 打印每轮 **messages**、**tool_call**、**Observation**。

### 读输出
核对 [2] 的 tool_calls 与 [3] 的 ToolMessage 是否匹配。

对照：`04_debugging.py`
"""

SEC4_CODE = BOOTSTRAP + """import ast
import operator

from langchain_core.tools import tool
from _common import WEATHER_DB, get_api_key, run_agent

@tool
def get_weather(city: str) -> str:
    return WEATHER_DB.get(city.strip(), f"{city}：暂无")

@tool
def calculator(expression: str) -> str:
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
    def ev(n):
        if isinstance(n, ast.Constant):
            return float(n.value)
        if isinstance(n, ast.BinOp):
            return ops[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError("invalid")
    return str(int(ev(ast.parse(expression, mode="eval").body)))

q = "杭州天气怎样？顺便算 12*8。"
if not get_api_key():
    print("未配置 Key，无法演示 debug 轨迹。")
else:
    print("用户:", q)
    ans = run_agent(q, [get_weather, calculator], max_rounds=6, verbose="debug")
    print("\\n【最终】", ans)
"""

FAQ = """---

## 常见问题

1. 模型不调工具却编天气 → 加强 system prompt 或检查是否幻觉。  
2. `safe_tools=True` → 异常变 Observation，进程不崩。  
3. 练习见 `examples/exercises/`。
"""


def main() -> None:
    cells = [
        _md(TITLE),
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
        _md(FAQ),
    ]
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "pygments_lexer": "ipython3"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(cells)} cells)")


if __name__ == "__main__":
    main()
