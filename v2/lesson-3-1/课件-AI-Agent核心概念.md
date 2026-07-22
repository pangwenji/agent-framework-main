# AI Agent 核心概念 — 学习课件

**课程名称**：《AI Agent 核心概念》

对应：**Part 3 · Agent 入门**。四个知识点：**Agent vs Chain 区别**、**ReAct 循环**、**Function Calling**、**框架对比**。

**学习目标**：学完后，你应能先判断任务是否真的需要 Agent，再设计工具 schema、执行边界、停止条件和失败兜底；不应把“调了模型”误当成“动作已执行”。

---

## 总览：从「固定流水线」到「会自己选下一步」

![Chain vs Agent](./assets/diagrams/01-chain-vs-agent.svg)

前几课你已经会：**调模型**、**绑工具**（lesson-2-2）、**ReAct 思想**（lesson-2-5）、**RAG 检索**（lesson-2-3/4）。本课把这些收束成 **Agent 是什么、和 Chain 差在哪、工程上怎么落地**。

可以先用一句话区分：

- **Chain**：开发者写死「先 A 再 B」；模型只负责每一步里的生成。
- **Agent**：开发者提供工具与边界；**模型决定**要不要调工具、何时结束。

---

## 1. Agent vs Chain 区别

| | Chain（链） | Agent（智能体） |
|---|-------------|-----------------|
| **谁决定路径** | 开发者在代码里 **写死** 步骤顺序 | 模型根据目标 **选择** 是否调工具、何时结束 |
| **典型形态** | `prompt \| llm`、多步 `RunnableSequence` | `create_agent` / 工具循环，直到不再 `tool_calls` |
| **适合** | 流程稳定、输入输出格式固定 | 开放任务、需要查算、需要多轮试错 |
| **风险** | 改需求常要 **改链** | 要控 **轮次、权限、成本**，防乱跑 |

对照代码：`examples/reference/01_chain_vs_agent.py`。

**自检**：客服「先分类再回复」更像 Chain 还是 Agent？为什么？

<details>
<summary>参考思路（先自己想再点开）</summary>

更像 **Chain**：分类标签集合与后续回复模板通常由产品/研发固定；除非允许模型自由选工具查订单库，才接近 Agent。
</details>

---

## 2. ReAct 循环

![ReAct 循环](./assets/diagrams/02-react-loop.svg)

**ReAct**（*ReAct: Synergizing Reasoning and Acting in Language Models*）= **Reasoning（推理）** + **Acting（行动）**：模型不只「想」，还要「做」——把中间步骤交给**外部工具 / 环境**，再根据**真实反馈**继续想，直到能给出 **Final Answer**。

lesson-2-5 已从 **提示工程** 角度介绍过 ReAct 思想；本课从 **Agent 工程** 角度把它当作 **核心控制循环**：开发者提供工具与边界，模型在循环里决定「下一步调什么、何时停」。

### 2.1 四步循环

| 步骤 | 含义 | 谁产出 | 典型内容 |
|------|------|--------|----------|
| **Reasoning / 决策** | 当前该怎么推进？ | 模型 | 决定先调乘法工具（内部推理未必作为文本输出） |
| **Action** | 具体执行什么？ | 模型 **提议** | 调用 `multiply(23, 17)` |
| **Observation** | 执行结果是什么？ | **工具 / 环境** | `391`（不能靠模型编造） |
| **Final Answer** | 任务完成，输出结论 | 模型 | `440` |

循环逻辑：**决策 → Action → Observation →（再决策）→ … → Final Answer**。  
Observation 必须来自**真实执行**——这是 ReAct 比「一次问完」和纯 CoT 更可靠的关键：算术、查库、搜网这类步骤，中间结果由工具给出，模型只负责编排。

### 2.2 经典形态 vs 现代形态

| | **经典 ReAct（论文）** | **现代 tool calling（本课示例）** |
|---|------------------------|-----------------------------------|
| Action 表达 | 纯文本，如 `Action: multiply[23, 17]` | 结构化 `tool_calls`（函数名 + JSON 参数） |
| Observation 回填 | 拼进 prompt：`Observation: 391` | `ToolMessage` / 原生 API 的 `role: "tool"` |
| 解析 | 需正则 / 专用 parser，易漏格式 | API 直接返回结构化字段，更稳 |
| 与 ReAct 关系 | **原教旨** | **同一思想的工程实现**（见下节 Function Calling） |

两种形态**循环结构相同**，差别在 Action 的**接口层**——不是两套 Agent 理论。

### 2.3 示例轨迹（对照代码）

问题：`帮我算 (23 * 17) + 49，只要最终结果。`  
代码：`examples/reference/02_react_loop.py`（用 **`langchain.agents.create_agent`** 跑 ReAct 工具循环，并打印轨迹）。

预期输出（有 Key 时）：

```
--- 第 1 轮 ---
[Action] multiply({'a': 23, 'b': 17})
[Observation] 391

--- 第 2 轮 ---
[Action] add({'a': 391, 'b': 49})
[Observation] 440

--- 第 3 轮 ---
[Observation] 无工具调用，模型给出 Final Answer
  回答: 440
```

读轨迹时注意：

- **一轮** = 一次「调模型 → 若有 tool_calls 则执行 → 回填 Observation」；复杂任务往往 **多轮**。
- `[Action]` 对应 ReAct 的 **Acting**；`[Observation]` 来自 `@tool` 函数的真实返回值，不是模型续写。
- 最后一轮没有 Action，直接 **Final Answer**——循环退出条件通常是「模型不再返回 `tool_calls`」。

无 API Key 时无法运行，需先配置 `DASHSCOPE_API_KEY`。

### 2.4 和 CoT、一次问完的区别

| | **一次问完** | **CoT（思维链）** | **ReAct** |
|---|-------------|-------------------|-----------|
| 中间步骤 | 无 | 模型**自己写**推理链 | 模型编排，**工具执行**关键步骤 |
| 算术 / 查库 | 易幻觉 | 长算式仍可能算错 | 交给计算器 / DB，Observation 可信 |
| 成本 | 最低 | 多占 Token | 多轮 API + 工具调用 |
| 适用 | 简单问答 | 逻辑推理、可展示步骤 | 需**真实外部信息**或**精确计算** |

任务分解帮助模型明确下一步；ReAct 则把需要真实数据或精确计算的步骤交给工具，再根据 Observation 继续。

### 2.5 Agent 视角下的工程要点

ReAct 循环由 **`create_agent`**（LangChain Agent 工厂，底层是 LangGraph 状态图）驱动；应用层仍可设边界：

- **运行上限**：手写循环可用 `max_rounds`；`create_agent` 示例通过 `config["recursion_limit"]` 限制图执行步数。
- **工具白名单**：只暴露业务允许的函数；模型无法调用未注册 API。
- **Observation 截断 / 格式化**：搜索结果过长时要摘要后再回填，避免撑爆上下文。
- **观测什么**：生产环境应记录工具名、参数、耗时、结果摘要、错误类型与停止原因；不把完整的内部推理文本当作必需日志。

**自检 1**：ReAct 和「一次把问题问完」的根本差别是什么？

<details>
<summary>参考思路</summary>

一次问完没有 **Observation 反馈**；复杂计算或查库时，模型容易幻觉。ReAct 把中间结果交给工具算/查，再基于真实 Observation 继续推理。
</details>

**自检 2**：如果某轮 Observation 是工具报错（如「城市不存在」），模型接下来可能怎么做？这算 ReAct 失效吗？

<details>
<summary>参考思路</summary>

模型可能换参数重试、改调别的工具，或向用户澄清——这正是 ReAct 的价值（根据反馈纠偏）。失效模式是：**无视错误 Observation 继续编造**、**同一 Action 死循环**；应用层用轮次或步数上限、重复调用检测与超时来兜底。
</details>

---

## 3. Function Calling

![Function Calling](./assets/diagrams/03-function-calling.svg)

**Function Calling / Tool Calling** 指：把工具定义成 **结构化 schema** 交给模型；模型返回 **`tool_calls`**（函数名 + 参数 JSON）；应用层校验、执行并把结果回填，再让模型继续生成。

常见有两类“模型使用外部能力”的形式，但只有 B 直接展示了本课的 `tool_calls` 闭环：

| | **A. 平台内置** | **B. 本地 Python @tool** |
|---|-----------------|---------------------------|
| 谁执行 | 云厂商服务端（如通义 `enable_search` 联网） | 你的 Python 代码 |
| 是否能看到 `tool_calls` | 通常不能，更像平台托管能力 | 能，需应用层 `invoke` + `ToolMessage` |
| 你能控制 | 开关、配额 | 鉴权、校验、审计、限流 |

对照代码：`examples/reference/03_function_calling.py`（先跑 **A 平台搜索**，再跑 **B 本地 get_weather** 五步链路）。

```mermaid
sequenceDiagram
  participant U as 用户
  participant L as LLM
  participant A as 应用层
  U->>L: 用户消息 + tools schema
  L->>A: tool_calls（提议，未执行）
  A->>A: @tool 真正执行
  A->>L: ToolMessage 回填
  L->>U: 最终自然语言回答
```

要点：

- **`@tool` + `bind_tools`**：LangChain 侧的常见写法。
- **执行权在应用**：模型只「提议调用」，应用层必须做权限、参数校验、审计、限流与超时。涉及删除、付款、发布等副作用时，还需要幂等键或人工确认。
- **与 ReAct**：同一思想，**接口层**不同。

对照代码：`examples/reference/03_function_calling.py`。

**自检**：为什么不能让模型「自己执行」工具而不经过你的运行时？

<details>
<summary>参考思路</summary>

否则无法做鉴权、参数校验、审计日志，也无法防止模型被诱导调用危险 API（删库、转账等）。
</details>

---

## 4. 框架对比

![框架对比](./assets/diagrams/04-framework-compare.svg)

| 框架 | 擅长 | Agent 相关能力 | 与本仓库 |
|------|------|----------------|----------|
| **LangChain / LangGraph** | LCEL、工具、图状态机 | `create_agent`、多节点 Agent 图 | **本课主代码** |
| **LlamaIndex** | RAG、索引、数据框架 | Workflow、`FunctionAgent` | lesson-2-3 / 2-4 |
| **AutoGen / CrewAI 等** | 多 Agent 角色协作 | 对话编排、分工 | 概念了解，后续课可展开 |

选型没有「唯一正确答案」：看团队已有栈、是否要重度 RAG、是否要可视化编排、运维与社区生态。

对照：`examples/reference/04_framework_compare.py`（打印对比表，**不调 API**）；细节见 Notebook **§4**。

**自检**：只做「固定两步翻译+摘要」时，先上 Agent 框架是否过度？

<details>
<summary>参考思路</summary>

是。两步顺序固定、无工具选择，用 **Chain / LCEL** 更简单、更省成本、更好测。
</details>

---

## 练习（先做再看参考）

题目与骨架位于 `examples/exercises/`。建议独立完成后再对照 `examples/reference/`。讲师参考答案：`examples/exercises/练习参考.md`。

### 练习 A — 判断 Chain 还是 Agent

补全三个场景（发票 OCR 入库、开放域助手、客服分类+模板），分别标注 Chain / Agent 并写一句理由。

- 骨架：`examples/exercises/exercise_01_chain_vs_agent.py`

### 练习 B — 读 ReAct 轨迹

运行 `02_react_loop.py`（或 Notebook §2），在骨架里标注 Action / Observation / Final Answer，并写出循环停止条件。

- 骨架：`examples/exercises/exercise_02_react_trace.py`

### 练习 C — Function Calling 数据流

按正确顺序填写 5 个步骤名称（见骨架中的可选词列表）。

- 骨架：`examples/exercises/exercise_03_function_calling_flow.py`

### 练习 D — 框架选型

针对「企业内部制度问答（已有向量库）」与「多角色写周报协作」，各写推荐框架 + 一句理由。

- 骨架：`examples/exercises/exercise_04_framework_pick.py`

---

## 常见问题

1. **有 RAG 了，为什么还要 Agent？**  
   RAG 解决「带什么资料回答」；Agent 解决「要不要查、查几次、是否再调别的工具」。常组合，但职责不同。

2. **ReAct 和 Function Calling 是两套东西吗？**  
   思想相同；工程上 Function Calling 用结构化 `tool_calls`，比纯文本 `Action:` 更好解析。

3. **模型一直调工具停不下来怎么办？**  
   手写循环设 `max_rounds`；`create_agent` 设 `recursion_limit`，并配合超时、费用上限和重复调用检测。

4. **固定两步翻译+摘要，用 Agent 行不行？**  
   能跑但过度：Chain 更简单、更省、更好测。Agent 适合路径不固定的任务。

---

## 延伸阅读

- Notebook 一体版：`examples/reference/01.ipynb`
- LangChain Agents：<https://docs.langchain.com/oss/python/langchain/agents>
- LangChain Tools：<https://docs.langchain.com/oss/python/langchain/tools/>
- ReAct 论文（概念）：*ReAct: Synergizing Reasoning and Acting in Language Models*

**过关标准**：给出一个新场景时，你能先证明为什么需要 Agent，再列出允许的工具、参数约束、最大轮次、错误处理、高风险确认点与最终验收条件。
