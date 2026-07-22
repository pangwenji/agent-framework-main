# Part 2 · LlamaIndex 数据框架

本课通过一个 Notebook 跑通 `Document → Node → VectorStoreIndex → QueryEngine`。

## 运行

```bash
cd lesson-2-3
uv sync
cp .env.example .env
uv run jupyter notebook examples/references/01.ipynb
```

在 `.env` 中填写 `DASHSCOPE_API_KEY` 可使用真实的 Embedding 与 LLM；不填时 Notebook 使用 Mock 实现，只适合验证 API 与数据流，不能用来判断语义召回质量。

## 学习顺序

1. 先运行环境格，确认项目根目录和 Key 状态。
2. 按 ①～④ 顺序运行，每节先预测输出，再执行。
3. 完成课件练习，重点记录 Node 数量、召回来源和 `similarity_top_k` 的变化。
