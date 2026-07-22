# Part 2 · 框架篇：LangChain 入门（意图识别客服 Demo）

知识点：**LCEL 声明式编排**、**Prompt Template**、**Chain 串联**、**输出解析器**。

## 学习目标

- 会用 **Runnable / `|` 管道** 组合一条最小的客服意图识别链。
- 会编写 **ChatPromptTemplate**，把客服规则、候选意图和用户消息组织成稳定模板。
- 能把“先抽信号、再判意图、再给路由建议”的逻辑拆成可复用的 **Chain**。
- 会把模型输出整理成 **字符串 / JSON / Pydantic 对象**，便于系统后续接入。

## 资料与代码布局

| 路径 | 说明 |
|------|------|
| [课件-LangChain入门.md](./课件-LangChain入门.md) | 概念梳理 + 客服场景示例 + 练习题目 |
| [examples/reference/](./examples/reference/) | **参考实现**：四个知识点对应四个可运行客服 demo |
| [pyproject.toml](./pyproject.toml) / [uv.lock](./uv.lock) | 依赖声明与锁定（**uv**） |
| [.env.example](./.env.example) | 环境变量示例（DashScope Key） |

本章示例统一使用 **阿里云灵积 DashScope** 上的 **通义千问（Qwen）**（`ChatTongyi`），不使用 OpenAI API。

## 环境准备

需先安装 [uv](https://docs.astral.sh/uv/)（单机一次：`curl -LsSf https://astral.sh/uv/install.sh | sh` 或依官方文档安装）。

```bash
cd lesson-2-1
uv sync                    # 按 uv.lock 创建 .venv 并安装依赖
cp .env.example .env       # 填入 DASHSCOPE_API_KEY
```

运行参考示例（需网络与有效 Key）。任选其一：

```bash
uv run python examples/reference/01_lcel_pipe.py
# 或：source .venv/bin/activate   # Windows: .venv\Scripts\activate
#     python examples/reference/01_lcel_pipe.py
```

## 建议学习顺序

1. 先读 **课件**，理解一条客服消息是如何经过 Prompt、模型、解析器变成意图结果的。
2. 再按顺序跑 **reference**：
   - `examples/reference/01_lcel_pipe.py`
   - `examples/reference/02_prompt_template.py`
   - `examples/reference/03_chain_multi_strp.py`
   - `examples/reference/04_output_parser.py`
3. 复制参考脚本后完成课件中的改写任务，重点练“多步串联”和“结构化输出”。

## 本章范围

这一章的重点不是做完整客服系统，而是借“意图识别客服”这个业务壳子，理解 LangChain 的四个基础能力：

- **LCEL**：怎么把处理步骤接起来
- **Prompt Template**：怎么把业务规则和变量组织清楚
- **Chain**：怎么把前一步结果带进下一步
- **输出解析器**：怎么把模型结果收成程序可消费的结构

后续如果继续做多轮客服、工具调用、知识库问答，都还是在这条基础链路上继续往前搭。 
