# LangChain 入门 — 学习课件

对应：**Part 2 · 框架篇**。本章统一围绕一个业务主线来学：**意图识别客服**。四个知识点仍然是：**LCEL**、**Prompt Template**、**Chain 串联**、**输出解析器**。

**学习目标**：学完后，你应能画出 `Prompt → Model → Parser` 的数据流，并独立写出一条能返回结构化客服意图的最小链。

**建议起点**：在 `lesson-2-1` 目录执行 `uv sync`，并将 `.env.example` 复制为 `.env`。本课的模型调用需要有效的 `DASHSCOPE_API_KEY`。

---

## 1. LCEL：声明式编排

![LCEL 最小链路](./assets/diagrams/01-lcel-overview.svg)

看这张图时，大家先把它当成一条最小客服识别链：用户发来一句消息，链路把它加工一遍，最后产出一个系统可以继续使用的判断结果。

**LCEL**（LangChain Expression Language）指用 **`Runnable`** 对象与 **管道运算符 `|`** 把「Prompt → 模型 → 后处理」这类步骤 **线性组合** 起来。

放到客服场景里，可以把它理解成：

- **Prompt**：告诉模型有哪些候选意图、要遵守哪些业务规则。
- **Model**：根据用户消息做判断。
- **Parser**：把输出整理成稳定文本或结构化结果。

最关键的心智模型还是一样：**数据从左流到右；每一步只负责一件事。** 业务换了，链的组织方式并没有变。

对照代码：`examples/reference/01_lcel_pipe.py`。

补充一下本章里经常会看到的 `temperature`：它可以理解成控制模型“乖不乖”的参数。像客服意图识别这种**分类任务**，目标是稳定、准确、不跑偏、严格按规则输出，所以通常会把温度设得比较低，比如 `0.0 ~ 0.3`，本章示例里用 `0.2` 就是很合适的选择；如果是广告文案、故事扩写这类更强调创意和多样性的任务，才会考虑更高温度。

**自检**：如果输入是一条“怎么还没发货”的用户消息，那么 `prompt | llm | parser` 这三步分别在做什么？

---

## 2. Prompt Template

真实客服场景里，提示词几乎不可能只是一句随手写的字符串。你通常要同时管理：

- 系统角色与输出约束
- 候选意图集合
- 客服业务规则
- 用户本轮消息

这就是 **Prompt Template** 的价值：它把“固定规则”和“动态输入”拆开，让同一套意图识别逻辑可以反复复用。

在这一章里，你可以重点关注三个变量：

- **`user_message`**：用户原始消息
- **`candidate_intents`**：候选意图列表，如退款申请、催发货、投诉反馈、商品咨询
- **`service_policy`**：业务规则，例如“只能从给定意图中选一个，证据不足时选其他咨询”

所以 Prompt Template 不是为了“写得更高级”，而是为了**让客服规则、输入变量、输出约束更可维护**。

对照代码：`examples/reference/02_prompt_template.py`。

**自检**：如果今天把候选意图从 4 类扩成 8 类，模板化写法比手工拼字符串的好处是什么？

---

## 3. Chain 串联（多步）

![多步 Chain 数据流](./assets/diagrams/02-chain-flow.svg)

看这张图大家重点抓一件事：客服判断往往不是一步拍脑袋完成的，而是先抽信号，再把这些信号带到下一步做更稳定的意图判断。

单段 `prompt | llm` 只能完成一步任务；但客服真实链路更像这样：

1. 先从用户消息中抽取关键词、情绪、订单相关信号。
2. 再结合这些中间结果输出意图判断和路由建议。

这时就要用到：

- **`RunnablePassthrough`**：原样透传输入字典。
- **`RunnablePassthrough.assign(xxx=subchain)`**：在原有输入上新增字段，例如把 `signals` 挂回输入，供下游继续使用。

这个模式特别适合客服链路，因为很多业务判断都不是“一步到位”，而是**先把证据抽出来，再做最终决策**。

对照代码：`examples/reference/03_chain_multi_strp.py`（文件名中的 `strp` 是历史命名，内容是 multi-step chain）。

**自检**：为什么“先抽信号，再判意图”通常会比直接让模型一步输出全部结论更容易调试？

---

## 4. 输出解析器

客服系统真正想要的，通常不是一段“差不多能看懂”的自然语言，而是能直接交给程序的字段，比如：

- 意图类别
- 紧急程度
- 情绪判断
- 路由对象
- 回复策略

这就是输出解析器的意义：把模型输出从“会说话”收束成“系统能接住”。

| 解析器 | 在客服场景里的典型用途 |
|--------|------------------------|
| `StrOutputParser` | 只想先拿一句简短的识别结论或摘要。 |
| `JsonOutputParser` + `Pydantic` | 需要固定字段，方便后续路由、质检、统计。 |

如果后面真的要接工单系统、客服工作台或埋点分析，结构化输出几乎是必须的。

对照代码：`examples/reference/04_output_parser.py`。

**自检**：如果模型只返回一句“用户很生气，应该尽快处理”，为什么这对程序来说通常还不够？

---

## 练习（先做再看参考）

本课暂无独立骨架目录。请先复制对应的 `examples/reference/` 脚本到你自己的练习目录，再按下列要求改写，避免直接在参考答案上填空。

### 练习 A — LCEL 最小链

用 `ChatPromptTemplate` + `ChatTongyi` + `StrOutputParser` 拼出一条最小链，对用户输入 `{user_message}` 输出一句意图识别结论。

- 目标：只输出一个主要意图，并用一句话说明原因。
- 起点：`examples/reference/01_lcel_pipe.py`

### 练习 B — Prompt 变量

写一个模板：把候选意图、客服规则和用户消息作为变量注入，让模型根据 `{candidate_intents}`、`{service_policy}`、`{user_message}` 判断主要意图。

- 起点：`examples/reference/02_prompt_template.py`

### 练习 C — 两步串联

第一步：从 `{user_message}` 抽取关键词 / 情绪 / 是否涉及订单退款等信号。第二步：根据 `user_message` 与 `signals` 输出意图判断和路由建议。**必须用** `RunnablePassthrough.assign`。

- 起点：`examples/reference/03_chain_multi_strp.py`

### 练习 D — JSON 输出

定义一个简单的 `Pydantic` 模型（例如 `intent: str`, `urgency: str`, `route_to: str`），用 `JsonOutputParser` 让模型返回结构化客服识别结果。

- 起点：`examples/reference/04_output_parser.py`

---

## 常见问题

1. **`ImportError`**：在 `lesson-2-1` 下执行 `uv sync`，或用 `uv run python ...` 让 uv 自动选用项目虚拟环境。  
2. **401 / API Key**：检查 `.env` 中的 `DASHSCOPE_API_KEY` 是否填写正确，以及脚本里的 `load_dotenv()` 是否读到了项目根目录。  
3. **分类不稳定**：先减少候选意图数量、降低温度、把业务规则写得更明确，再考虑加复杂链路。  
4. **JSON 解析失败**：在 Prompt 中明确“只输出合法 JSON”，并用解析器约束固定 schema。  

---

## 延伸思考

当你把这一章学完后，可以继续想两个问题：

1. 如果用户连续追问两轮，意图识别是否要结合历史消息？
2. 如果系统已经识别出“退款申请”，下一步是不是应该交给工具调用或工单系统？

这也是后续“工具调用”“记忆”“RAG”这些章节会继续展开的方向。

**过关标准**：不看参考代码，能说清每个环节的输入与输出，并让练习 D 稳定返回可通过 Pydantic 校验的结果。
