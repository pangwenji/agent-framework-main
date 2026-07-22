# Agent Framework Course

一套面向 Python 开发者的 AI 应用与 Agent 工程课程，从 LangChain 基础链路出发，逐步进入 RAG、向量检索、Prompt Engineering、工具调用与 LangGraph 状态机。

课程不只讲 API，更关心学生能否回答三个问题：

1. 数据从哪里来，又流向哪里？
2. 模型、工具和应用层各自负责什么？
3. 如何验证结果，并在失败时安全停止？

## 课程地图

| 阶段 | 课程 | 你将掌握 |
|------|------|------------|
| Part 2 · 框架基础 | [2-1 LangChain 入门](./v2/lesson-2-1/) | LCEL、Prompt Template、多步 Chain、输出解析 |
| Part 2 · 工具与会话 | [2-2 LangChain 工具与记忆](./v2/lesson-2-2/) | `@tool`、`tool_calls`、`ToolMessage`、会话历史 |
| Part 2 · RAG 数据流 | [2-3 LlamaIndex 数据框架](./v2/lesson-2-3/) | Document、Node、分块、VectorStoreIndex、QueryEngine |
| Part 2 · 检索进阶 | [2-4 向量检索与混合检索](./v2/lesson-2-4/) | Chroma、FAISS、top-k、MMR、BM25、RRF |
| Part 2 · 提示工程 | [2-5 Prompt Engineering](./v2/lesson-2-5/) | Few-shot、可验证中间结果、ReAct、结构化输出、版本管理 |
| Part 3 · Agent 概念 | [3-1 AI Agent 核心概念](./v2/lesson-3-1/) | Chain vs Agent、ReAct 循环、Function Calling、框架选型 |
| Part 3 · 图编排 | [3-2 LangGraph 状态机](./v2/lesson-3-2/) | State、Node / Edge、分支、循环、checkpoint、human-in-the-loop |
| Part 3 · 实战 | [3-3 Agent 实战与练习](./v2/lesson-3-3/) | 多工具协作、错误处理、调试、运行上限与日志 |

## 推荐学习顺序

```text
LangChain 最小链
  → 工具调用与会话历史
  → RAG 数据流与检索调优
  → Prompt 的结构化与版本化
  → Agent 决策循环
  → LangGraph 可恢复状态机
  → 多工具 Agent 实战
```

建议按 `2-1 → 2-2 → 2-3 → 2-4 → 2-5 → 3-1 → 3-2 → 3-3` 学习。如果已经熟悉 RAG，可从 3-1 开始，但建议先确认自己能手写 `tool_calls → 执行工具 → ToolMessage` 闭环。

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/MetaNodeAcademy/agent-framework.git
cd agent-framework/v2
```

### 2. 安装环境

建议使用：

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)
- Jupyter（Notebook 课程需要）

每一课都有独立的 `pyproject.toml` 和 `uv.lock`。进入对应目录后执行：

```bash
cd lesson-3-1
uv sync --locked
cp .env.example .env
```

### 3. 配置模型

课程示例主要使用 DashScope / Qwen。如需真实模型调用，在当前课程的 `.env` 中填写：

```dotenv
DASHSCOPE_API_KEY=your_api_key
DASHSCOPE_LLM_MODEL=qwen-plus
```

`.env` 已被 Git 忽略。不要把 API Key 写入 Python、Notebook、课件或日志。

## 有 Key 与无 Key 的区别

| 运行模式 | 适合验证 | 不能证明 |
|----------|----------|----------|
| **无 Key / Mock** | API 用法、数据流、状态机、分支、错误处理形态 | 语义召回质量、模型是否稳定调用工具 |
| **真实 Key** | 结构化输出、意图识别、工具选择、多轮 Agent 轨迹 | 生产级可靠性；仍需固定测试集、权限和监控 |

各课的具体运行要求以该目录中的 `README.md` 为准。

## 目录结构

```text
v2/
├── lesson-2-1/ ... lesson-2-5/   # 框架、RAG 与 Prompt Engineering
└── lesson-3-1/ ... lesson-3-3/   # Agent、LangGraph 与实战

lesson-x-x/
├── README.md                   # 运行说明与学习顺序
├── 课件-*.md                    # 面向学生的主课件
├── assets/diagrams/             # 课件配图
├── examples/reference[s]/       # 可运行参考实现
├── examples/exercises/          # 练习骨架（部分课程）
├── pyproject.toml
└── uv.lock
```

## 怎么学效果更好

1. **先预测，再运行**：执行脚本前，先写下你认为的输入、输出和中间状态。
2. **先改练习，再看参考**：不要只跑 reference。能改动输入、字段、分支或工具，才算真正理解。
3. **检查证据，不只看最终文本**：RAG 要看召回 Node，Agent 要看 Action / Observation，LangGraph 要看 State 和路由。
4. **以过关标准收尾**：每份课件末尾都有自检或验收要求；能脱离课件说清楚，再进入下一课。

## 安全与工程约束

- 模型返回 `tool_calls` 只代表调用提议，并不代表操作已执行。
- 应用层必须负责参数校验、鉴权、超时、限流、审计与错误分类。
- 删除、付款、发布等高风险副作用应使用幂等键，必要时加入人工确认。
- 生产日志不应原样记录 Key、用户隐私、数据库连接串或过长的工具返回。
- `InMemorySaver`、MockEmbedding 和教学用假数据只用于学习与测试，不应直接用于生产。
