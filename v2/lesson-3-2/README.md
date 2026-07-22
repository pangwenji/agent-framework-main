# Part 3 · LangGraph 状态机

本课覆盖 StateGraph、State merge、节点与边、条件分支、循环、checkpoint 和 human-in-the-loop。

## 建议路线

```bash
cd lesson-3-2
uv sync
cp .env.example .env

# 先跑纯图示例
uv run python examples/reference/01_state_graph.py
uv run python examples/reference/03_conditional_branch.py
uv run python examples/reference/05_checkpoint_resume.py
uv run python examples/reference/06_human_in_loop.py

# 再跑电商客服 Demo
cd app/agent
uv sync
uv run python main.py
```

无 `DASHSCOPE_API_KEY` 时，电商 Demo 使用关键词规则识别意图；有 Key 时使用 LLM 结构化分类。纯图参考脚本不依赖 Key。

## 资料

| 路径 | 内容 |
|------|------|
| [课件-LangGraph状态机.md](./课件-LangGraph状态机.md) | 学习主线、自检和验收标准 |
| [examples/reference/](./examples/reference/) | 6 个最小参考脚本 + Notebook |
| [examples/exercises/](./examples/exercises/) | 4 个练习骨架与参考答案 |
| [app/agent/](./app/agent/) | 电商客服综合 Demo |
