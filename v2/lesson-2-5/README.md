# Part 2 · Prompt Engineering：提示工程

知识点：**Few-shot**、**Chain-of-Thought（CoT）**、**ReAct（推理 + 行动）**、**结构化输出**、**提示词版本管理**。

## 学习目标

- 能解释 **Few-shot** 如何通过示例对齐输出格式与任务边界。
- 能把多步任务拆成可检查的中间结果，并区分“可验证依据”与“未校验的长推理文本”。
- 能区分 **经典 ReAct 文本格式** 与 **工具调用（tool calling）** 这一「现代 ReAct」形态。
- 会用 **Pydantic + `with_structured_output`** 把模型输出收敛为可校验的结构。
- 能采用 **文件化 / 版本化** 管理提示词，避免「只活在代码字符串里」。

## 资料与代码布局

| 路径 | 说明 |
|------|------|
| [课件-Prompt-Engineering.md](./课件-Prompt-Engineering.md) | 概念梳理 + 自检题 + 与示例代码的对应 |
| [assets/diagrams/](./assets/diagrams/) | SVG 插图 |
| [examples/reference/](./examples/reference/) | 参考脚本（可按序运行） |
| [examples/exercises/](./examples/exercises/) | 练习骨架 |
| [examples/prompts/](./examples/prompts/) | **版本化提示词**示例（v1 / v2） |
| [pyproject.toml](./pyproject.toml) | 依赖（**uv**） |
| [.env.example](./.env.example) | 环境变量 |

本章使用 **LangChain** + **ChatTongyi（通义）**；**未配置 Key** 时各脚本仍 **`print` 拼好的 Prompt 或降级说明**，便于课堂只看模板不接网。

## 环境准备

```bash
cd lesson-2-5
uv sync
cp .env.example .env
```

在 `.env` 中填写 `DASHSCOPE_API_KEY` 以调用真实模型。

## 运行参考示例

```bash
uv run python examples/reference/01_few_shot.py
uv run python examples/reference/02_chain_of_thought.py
uv run python examples/reference/03_react_tool_loop.py
uv run python examples/reference/04_structured_output.py
uv run python examples/reference/05_prompt_versioning.py
```

### 练习列表

| 练习 | 文件 |
|------|------|
| A — Few-shot | `examples/exercises/exercise_01_few_shot.py` |
| B — CoT | `examples/exercises/exercise_02_chain_of_thought.py` |
| C — 工具 / ReAct 风格 | `examples/exercises/exercise_03_react.py` |
| D — 结构化输出 | `examples/exercises/exercise_04_structured.py` |
| E — 提示词版本 | `examples/exercises/exercise_05_versioning.py` |

## 本章边界

- 不替代 **安全红队 / 系统级护栏** 专题。
- 不展开 **完整 Agent 框架**（LangGraph 等）——仅对齐 ReAct **思想**与 **tool calling** 最小闭环。
- **多轮评测与自动回灌**（prompt 优化平台）仅作课件延伸。
