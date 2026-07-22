# Prompt Engineering — 学习课件

对应：**Part 2 · 提示工程**。五个知识点：**Few-shot**、**Chain-of-Thought（CoT）**、**ReAct**、**结构化输出**、**版本管理**。

**学习目标**：学完后，你应能把一个提示词当作可测试、可版本化的工程资产，而不是凭一次演示效果判断“好不好”。

---

## 总览：提示工程解决的是什么？

模型能力再强，也依赖你**如何描述任务**。提示工程关注的是：**约束、示例、格式、可解析性、可演进性**——而不是「多塞几个字就能变聪明」。

![Few-shot 结构示意](./assets/diagrams/01-few-shot.svg)

---

## 1. Few-shot（少样本提示）

在指令之外，补上若干 **「输入 → 期望输出」** 对，用来：

- 对齐 **输出格式**（标签集合、JSON 轮廓、语气长度）。
- 标明 **边界案例**（什么该拒绝、什么应转人工）。

代价：占用 **上下文长度**；示例选不好会 **误导**。

对照代码：`examples/reference/01_few_shot.py`（对比 zero-shot 与 2-shot）。

**自检**：什么时候 **1 条高质量示例** 比 **5 条平庸示例** 更有用？

---

## 2. 分解任务与可验证的中间结果

对 **多步任务**（算术应用题、带约束决策、长题干），先拆成可检查的子问题，通常比笼统地要求“仔细想”更容易评测。对学生或用户展示的应是 **简洁依据、关键计算或可验证中间量**，而不是要求模型暴露完整的内部推理文本。

![CoT 流程](./assets/diagrams/02-chain-of-thought.svg)

注意：

- **延迟与 Token** 可能上升；要用固定测试集衡量收益。
- 对高风险任务，不要把“写出了很长的理由”当作正确性证明；应校验条件、数据和工具结果。

对照代码：`examples/reference/02_chain_of_thought.py`。

**自检**：什么样的中间结果能被程序、工具或人工复核？为什么“文字更长”不等于“结果更准”？

---

## 3. ReAct：推理 + 行动

**ReAct** 强调 **推理** 与 **行动**（调用搜索、计算器、数据库、API）交替进行，用环境反馈纠正路线。

![经典 ReAct vs 现代 tool calling](./assets/diagrams/03-react.svg)

- **经典形态**：`Thought / Action / Observation` 的文本协议（解析成本高）。
- **现代形态**：`bind_tools` / **tool calling**，动作用结构化字段表达（本课推荐以此落地）。

对照代码：`examples/reference/03_react_tool_loop.py`。

**自检**：如果工具返回错误 Observation，模型可能表现出哪些失效模式？

---

## 4. 结构化输出（Structured Output）

把模型生成 **约束为 Pydantic（或 JSON Schema）**，在应用内得到 **可校验对象**，便于入库、编排与测试。

![结构化输出](./assets/diagrams/04-structured-output.svg)

LangChain：`ChatTongyi.with_structured_output(MyModel)`（需可用的 DashScope Key）。

对照代码：`examples/reference/04_structured_output.py`。

**自检**：结构化失败时，你的服务应 **重试**、**降级** 还是 **拒答**？依据是什么？

---

## 5. 版本管理

把 System 提示拆到 **版本化文件**（如 `customer_reply_v1.txt`），与 **Git / Code Review** 同步演进；避免提示只存在于代码字符串中无法 diff。

![提示词版本管理](./assets/diagrams/05-prompt-versioning.svg)

对照：`examples/prompts/customer_reply_v1.txt`、`customer_reply_v2.txt`；脚本 `examples/reference/05_prompt_versioning.py`。

**自检**：一次线上事故后，你如何 **定位** 是「模型升级」还是「提示词 v2 改动」导致？

---

## 练习（先做再看参考）

| 练习 | 文件 |
|------|------|
| A — Few-shot | `examples/exercises/exercise_01_few_shot.py` |
| B — CoT | `examples/exercises/exercise_02_chain_of_thought.py` |
| C — 工具循环 | `examples/exercises/exercise_03_react.py` |
| D — 结构化输出 | `examples/exercises/exercise_04_structured.py` |
| E — 版本对比 | `examples/exercises/exercise_05_versioning.py` |

---

## 常见问题

1. **Few-shot 要越多越好吗？**  
   不一定；要精选、覆盖关键分歧，并监控上下文长度。

2. **应该把哪些过程展示给用户？**  
   展示能帮助用户复核的条件、来源、公式和关键中间量；不依赖未经验证的长篇推理文本作为答案质量保证。

3. **结构化输出和「让模型输出 JSON 字符串」区别？**  
   前者常带 **解析协议与重试**；纯字符串更易出现 **非 JSON 杂音**。

4. **提示词改了怎么回归？**  
   固定 **测试用例集** + **同模型快照** + **人工抽检**；大改走 PR 说明。

---

## 延伸阅读

- LangChain ChatTongyi：<https://python.langchain.com/docs/integrations/chat/tongyi/>
- ReAct 论文思路（概念）：Reasoning + Acting
- Pydantic v2：<https://docs.pydantic.dev/latest/>

**过关标准**：准备一个至少 10 条的固定测试集，同时记录 prompt 版本、模型、参数、输出结构校验结果与人工判定，然后再比较 v1 / v2。
