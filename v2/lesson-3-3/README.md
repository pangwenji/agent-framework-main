# Part 3 · Agent 实战：《Agent实战与练习》

**课程名称**：《Agent实战与练习》

**知识点**：天气查询 Agent、多工具协作、错误处理、调试技巧。

## 学习目标

- 能搭建 **单工具天气 Agent**，用 `bind_tools` 完成查询与回答。
- 能让 Agent **按问题选择多个工具** 并多轮协作。
- 会在应用层 **捕获工具异常**，把错误写回 `ToolMessage` 供模型恢复。
- 会用 **verbose=debug** 在本地调试消息轨迹，并知道生产日志需要脱敏、截断与 trace ID。

## 资料布局

| 路径 | 说明 |
|------|------|
| [课件-Agent实战与练习.md](./课件-Agent实战与练习.md) | 概念 + 自检 + 练习 |
| [讲稿版-Agent实战与练习.md](./讲稿版-Agent实战与练习.md) | 授课讲稿 |
| [examples/reference/](./examples/reference/) | 脚本 `01`～`04` + Notebook |
| [examples/exercises/](./examples/exercises/) | 练习骨架 |

## 环境

```bash
cd lesson-3-3
uv sync
cp .env.example .env   # 填写 DASHSCOPE_API_KEY
```

## 运行示例

```bash
uv run python examples/reference/01_weather_agent.py
uv run python examples/reference/02_multi_tool_agent.py
uv run python examples/reference/03_error_handling.py
uv run python examples/reference/04_debugging.py
```

**一体 Notebook**（推荐）：

```bash
uv run jupyter notebook examples/reference/01.ipynb
```

同步 Notebook：`uv run python examples/reference/_gen_01_nb.py`

## 无 API Key

- §1 天气 Agent、§2 多工具：**离线轨迹示意**
- §3 错误处理、§4 调试：需 Key 看真实 `tool_calls`

## 先修

**lesson-3-1**（Agent / tool calling）建议学完；**lesson-3-2**（LangGraph）可选。
