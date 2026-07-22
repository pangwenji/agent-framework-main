# Part 3 · Agent 入门：AI Agent 核心概念

**课程名称**：《AI Agent 核心概念》

**知识点**：Agent vs Chain 区别、ReAct 循环、Function Calling、框架对比。

## 学习目标

- 能区分 **Chain** 与 **Agent**：谁决定下一步、各自适合什么场景。
- 能说明经典 **ReAct** 中的决策 / Action / Observation，并对照现代 tool calling 的结构化输出。
- 能描述 **Function Calling** 的 schema → tool_calls → 应用执行 → ToolMessage 回填链路。
- 能根据场景在 LangChain、LlamaIndex、多 Agent 框架之间做 **概念级选型**。

## 资料与代码布局

| 路径 | 说明 |
|------|------|
| [课件-AI-Agent核心概念.md](./课件-AI-Agent核心概念.md) | 概念梳理 + 自检题 + 练习题目 |
| [examples/reference/](./examples/reference/) | **参考实现**：每知识点一份可运行脚本 + 一体 Notebook |
| [examples/exercises/](./examples/exercises/) | **练习**：题目说明 + 待补全骨架 |
| [assets/diagrams/](./assets/diagrams/) | 课件与 Notebook 配图 |
| [pyproject.toml](./pyproject.toml) / [uv.lock](./uv.lock) | 依赖（**uv**） |
| [.env.example](./.env.example) | DashScope Key 示例 |

## 配图（SVG 中文乱码时）

在 `lesson-3-1` 目录执行，用 UTF-8 重新生成四张示意图：

```bash
uv run python assets/diagrams/_write_diagrams.py
```

## 环境准备

需先安装 [uv](https://docs.astral.sh/uv/)。

```bash
cd lesson-3-1
uv sync
cp .env.example .env
```

在 `.env` 中填写 `DASHSCOPE_API_KEY`（可选 `DASHSCOPE_LLM_MODEL`）。

## 运行参考示例

```bash
uv run python examples/reference/01_chain_vs_agent.py
uv run python examples/reference/02_react_loop.py
uv run python examples/reference/03_function_calling.py
uv run python examples/reference/04_framework_compare.py   # 无需 Key
```

或使用一体 Notebook（建议先 `uv sync`，内核选本项目 venv）：

```bash
uv run jupyter notebook examples/reference/01.ipynb
```

建议顺序：读 **课件** → 跑 **reference** / Notebook → 完成 **exercises**。

## 运行要求

第 1–3 节示例与 Notebook 需配置 **`DASHSCOPE_API_KEY`**（见 `.env.example`）。第 4 节框架对比不调 API。

## 先修与边界

**先修**：建议完成 **lesson-2-2**（工具与 `bind_tools`）、**lesson-2-5**（ReAct 思想）；检索侧可参考 lesson-2-3 / 2-4。

**本章不展开**：LangGraph 多节点编排、多 Agent 群聊、生产级鉴权限流、Agent 评测与监控（后续课）。

先把 **单 Agent + 工具循环** 走通，再考虑框架与工程化扩展。
