# Agent 实战与练习 — 学习课件

**课程名称**：《Agent实战与练习》

对应：**Part 3 · Agent 实战**。四个知识点：**天气查询 Agent**、**多工具协作**、**错误处理**、**调试技巧**。

**学习目标**：学完后，你应能为工具循环补齐输入校验、错误分类、超时 / 轮次上限、可观测日志与高风险操作的执行边界，而不只是让 Demo “看起来会调工具”。

**推荐**：边学边跑 `examples/reference/01.ipynb`。

---

## 总览：从「会概念」到「能落地」

![天气 Agent](./assets/diagrams/01-weather-agent.svg)

lesson-3-1 学了 Agent 是什么；lesson-3-2 学了 LangGraph 画流程图。本课用 **通义 + LangChain 工具循环** 做四个实战技能，为后续项目打样。

| 节 | 你要会什么 | 类比 |
|----|------------|------|
| 1 天气 Agent | 单工具 + 循环 | 问 Siri 今天天气 |
| 2 多工具 | 模型选不同工具 | 助理：查天气又帮你算数 |
| 3 错误处理 | 工具挂了不崩 | 快递查询失败会提示换单号 |
| 4 调试 | 看清每轮消息 | 程序打日志排 bug |

---

## 1. 天气查询 Agent

![天气 Agent](./assets/diagrams/01-weather-agent.svg)

- 定义 `@tool get_weather`，`llm.bind_tools([get_weather])`。
- `run_tool_loop`：有 `tool_calls` 就执行工具，结果 `ToolMessage` 回填，直到模型直接回答。
- **System prompt** 要写清：查天气用工具，不要编造。

对照：`01_weather_agent.py` · Notebook **§1**。

**自检**：模型回答了天气但从未调用工具，可能是什么原因？

<details>
<summary>参考思路</summary>
Prompt 未强调必须用工具；或问题太模糊；或假数据已在训练记忆里（应坚持走工具以便可控）。
</details>

---

## 2. 多工具协作

![多工具协作](./assets/diagrams/02-multi-tool.svg)

- 一次 `bind_tools([weather, calculator, time])`。
- 模型可能在同一次响应中提议多个独立工具，也可能根据前一个 Observation 再决定下一步；不要把顺序写死在课件里。
- 工具 **description** 要写清用途，帮助模型选型。

对照：`02_multi_tool_agent.py` · Notebook **§2**。

**自检**：为什么要限制 `max_rounds`？

<details>
<summary>参考思路</summary>
防止模型反复调工具烧 token；也防止逻辑死循环。
</details>

---

## 3. 错误处理

![错误处理](./assets/diagrams/03-error-handling.svg)

- 工具 `raise` 时，应用层 **try/except**，把可操作的错误类型放进 `ToolMessage`。不要把堆栈、Key、数据库连接串或用户隐私原样回填给模型。
- 模型看到「工具执行失败: …」可 **换城市重试** 或 **换安全版工具**。
- 本课 `_common.run_tool_loop(..., safe_tools=True)` 统一包装。

对照：`03_error_handling.py` · Notebook **§3**。

**自检**：为什么错误信息要回填给模型，而不是只打日志？

<details>
<summary>参考思路</summary>
模型需要根据 Observation 决定下一步；仅打日志模型不知道失败，可能继续胡说。
</details>

---

## 4. 调试技巧

![调试技巧](./assets/diagrams/04-debugging.svg)

- `verbose="debug"`：每轮打印 **messages 列表**、`tool_call`、`Observation`。
- 对照：**tool_call 参数** 与 **工具实际入参** 是否一致；**Observation** 与工具返回值是否一致。
- 生产可接 LangSmith；入门先用手工日志。
- 日志要有请求 / 跟踪 ID，并对参数与 Observation 做脱敏和长度上限；“打印全部 messages”只适合受控的本地调试。

对照：`04_debugging.py` · Notebook **§4**。

**自检**：看到 `tool_calls` 为空但回答里却有具体气温，说明什么？

<details>
<summary>参考思路</summary>
可能在 **幻觉**，未走工具；应检查 prompt、是否强制工具、或换 temperature=0 并要求先调用工具。
</details>

---

## 练习

| 练习 | 骨架 |
|------|------|
| A 给 Agent 加「穿衣建议」工具 | `exercise_01_dress_advice.py` |
| B 三工具回答旅行问题 | `exercise_02_trip_agent.py` |
| C 为工具加 safe 包装 | `exercise_03_safe_wrapper.py` |
| D 用 debug 模式查一次轨迹 | `exercise_04_debug_run.py` |

参考答案：`examples/exercises/练习参考.md`。

---

## 常见问题

1. **必须 Key 吗？** §1–2 可看离线示意；§3–4 建议配 Key。  
2. **能否接真实天气 API？** 可以，把 `get_weather` 里换成 HTTP 请求即可，Agent 结构不变。  
3. **和 LangGraph 关系？** 本课用手写循环理解原理；复杂流程可迁到 3-2 状态图。

---

## 延伸阅读

- LangChain Tools：<https://docs.langchain.com/oss/python/langchain/tools/>
- lesson-3-1 / lesson-3-2 课件

**过关标准**：用一个成功输入、一个参数错误、一个工具超时和一个重复调用场景运行你的 Agent，证明它会在明确上限内返回结果、降级或停止，而不是无限重试。
