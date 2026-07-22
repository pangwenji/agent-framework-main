# Part 2 · 检索进阶：向量库 Chroma/FAISS、Embedding、检索优化、混合检索

知识点：**Embedding 与相似度**、**Chroma 持久化**、**FAISS 内存索引**、**检索参数与后处理**、**BM25 + 向量的混合检索**。

## 学习目标

- 能说明 **Embedding** 把文本映射到向量空间，以及 **余弦相似度 / 内积** 在检索中的直觉含义。
- 能对比 **Chroma**（嵌入式持久化库）与 **FAISS**（高性能近似检索）的常见使用场景。
- 会调 **top_k、得分阈值、MMR** 等手段缓解「召不回 / 噪声多」两类问题。
- 能理解 **混合检索**：**关键词（稀疏）+ 向量（稠密）** 互补，并用 **RRF** 等思路合并排序。

## 资料与代码布局

| 路径 | 说明 |
|------|------|
| [课件-向量检索与混合检索.md](./课件-向量检索与混合检索.md) | 概念梳理 + 自检题 + 与示例代码的对应关系 |
| [assets/diagrams/](./assets/diagrams/) | **SVG 插图**（与课件、讲稿引用路径一致） |
| [examples/reference/](./examples/reference/) | **参考实现**：每个知识点一份可运行脚本 |
| [examples/exercises/](./examples/exercises/) | **练习**：题目说明 + 待补全骨架代码 |
| [pyproject.toml](./pyproject.toml) / [uv.lock](./uv.lock) | 依赖声明与锁定（**uv**） |
| [.env.example](./.env.example) | 环境变量示例（DashScope Key） |

本章在 **LlamaIndex** 上做最小可运行演示，Embedding 默认走 **DashScope**（与 lesson-2-3 一致）；未配置 Key 时自动回退 **MockEmbedding / MockLLM**，仍可跑通结构。

## 环境准备

需先安装 [uv](https://docs.astral.sh/uv/)。

```bash
cd lesson-2-4
uv sync
cp .env.example .env
```

在 `.env` 中填写 `DASHSCOPE_API_KEY`（建议填写以获得真实向量与更好演示效果）。

## 运行参考示例

```bash
uv run python examples/reference/01_embedding_similarity.py
uv run python examples/reference/02_chroma_vector_store.py
uv run python examples/reference/03_faiss_vector_store.py
uv run python examples/reference/04_retrieval_tuning.py
uv run python examples/reference/05_hybrid_retrieval.py
```

建议顺序：读 **课件** → 对照跑 **reference** → 完成 **exercises**。

### 练习列表

| 练习 | 文件 |
|------|------|
| A — Embedding 与余弦相似度 | `examples/exercises/exercise_01_embedding.py` |
| B — Chroma 持久化 | `examples/exercises/exercise_02_chroma.py` |
| C — FAISS 索引 | `examples/exercises/exercise_03_faiss.py` |
| D — 检索调参与后处理 | `examples/exercises/exercise_04_retrieval_tuning.py` |
| E — 混合检索 RRF | `examples/exercises/exercise_05_hybrid.py` |

## 本章边界

本课聚焦 **向量库与检索形态**，不展开：

- 分布式向量库运维与容量规划
- 完整的生产级 Reranker 服务编排
- GraphRAG / Agentic RAG 工作流
