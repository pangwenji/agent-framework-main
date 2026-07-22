# Part 2 · LangChain 工具与记忆

本课学习 `@tool`、`bind_tools`、`ToolMessage` 与 `RunnableWithMessageHistory`，目标是跑通“模型提议调工具—应用执行—结果回填”和“按会话注入历史”两个最小闭环。

## 文件

| 路径 | 用途 |
|------|------|
| [课件-LangChain工具与记忆.md](./课件-LangChain工具与记忆.md) | 概念、自检题与练习 |
| [examples/references/](./examples/references/) | 3 个可运行参考脚本 |
| [pyproject.toml](./pyproject.toml) | 课程依赖 |

## 运行

```bash
cd lesson-2-2
uv sync
# 将 DASHSCOPE_API_KEY 写入 .env
uv run python examples/references/01_tool_decorator.py
uv run python examples/references/02_bind_tools_loop.py
uv run python examples/references/03_runnable_message_history.py
```

`01` 可在不调用模型的情况下看工具元数据；`02`、`03` 需要有效的 DashScope Key。

## 学习顺序

1. 先跑 `01`，查看工具名、描述与参数类型。
2. 再跑 `02`，从日志中指出 `AIMessage`、`tool_calls`、工具返回和 `ToolMessage`。
3. 最后跑 `03`，先用同一 `session_id` 追问，再换一个 `session_id` 验证会话隔离。
