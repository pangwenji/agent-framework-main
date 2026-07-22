# LangGraph 状态机 — 学习课件

**所属模块**：Part 3 · Agent 入门  
**先修**：lesson-3-1 的 Agent / tool calling 基本循环  
**学习主线**：State → Node → Edge → 条件分支 → 持久化 → interrupt / resume

## 0. 学完后你要能做到什么

1. 用 `StateGraph` 把多步流程写成可执行的图。
2. 说清每个节点读了哪些 State 字段、又更新了哪些字段。
3. 用条件边表达路由，用可验证的退出条件表达循环。
4. 用 checkpointer + `thread_id` 保存执行状态。
5. 用 `interrupt()` + `Command(resume=...)` 实现人工审批，并解释为什么 interrupt 前的副作用要幂等。

> 本课的中心问题不是“记住 API”，而是：**流程在什么状态下，为什么走向下一步？**

---

## 1. 先跑通，再读源码

### 1.1 环境

```bash
cd lesson-3-2
uv sync
cp .env.example .env    # 可选；填写 DASHSCOPE_API_KEY 启用 LLM 意图分类
```

### 1.2 先跑纯图示例（无 Key 也可运行）

```bash
uv run python examples/reference/01_state_graph.py
uv run python examples/reference/03_conditional_branch.py
uv run python examples/reference/05_checkpoint_resume.py
uv run python examples/reference/06_human_in_loop.py
```

### 1.3 再跑电商客服 Demo

```bash
cd app/agent
uv sync
uv run python main.py
```

无 Key 时，意图识别回退为关键词规则；有 Key 时，使用结构化 LLM 分类。其余物流、退款、优惠和人工审批都是本地教学逻辑。

**首次验收输入**：

- `我的 A10001 到哪了`：走 `shipping`。
- `A10001 我要退款 500`：走 `need_human`，等待 y/n。
- `有优惠券吗`：走 `coupon`。

---

## 2. 六个术语，先建心智模型

| 术语 | 小白版理解 | 代码中的作用 |
|------|--------------|----------------|
| **State** | 全流程共享的白板 | 节点从中读取上下文，返回增量更新 |
| **Node** | 一个工序 | 通常是 `(state) -> dict` 的 Python 函数 |
| **Edge** | 工序之间的箭头 | 固定边无条件；条件边读 State 选分支 |
| **compile** | 把图纸变成可执行程序 | `builder.compile(...)` 后才能 `invoke` |
| **Checkpointer** | 每步执行的存档 | 按 `thread_id` 保存 checkpoint |
| **interrupt** | 主动暂停，等外部输入 | 高风险操作前的人工审批 |

![StateGraph 心智模型](./assets/diagrams/01-state-graph.svg)

一句话记住：**State 是白板，Node 是工序，Edge 决定流向，Checkpointer 负责存档。**

---

## 3. State：节点返回“补丁”，不是整份拷贝

电商 Demo 的 State 在 `app/agent/core/state.py`：

```python
class CustomerServiceState(TypedDict):
    log: Annotated[list[str], operator.add]
    user_input: str
    phone: str
    order_id: str
    intent: Literal["shipping", "general", "refund", "coupon"]
    response: str
    refund_decision: Literal["pending", "approve", "reject", "need_human"]
    refund_amount: float
    pending_intent: Literal["", "shipping", "refund"]
```

三种 merge 规则：

| 字段类型 | 节点返回后发生什么 | Demo 示例 |
|----------|----------------------|-----------|
| 带 reducer 的 `log` | `operator.add` 把新 list 追加到旧 list | 每个节点只加一段日志 |
| 普通字段 | 新值覆盖旧值 | `intent`、`response` |
| 未出现的 key | 保持原值 | 物流节点不重写 `intent` |

好的节点返回：

```python
return {
    "log": ["shipping_service: 返回物流信息"],
    "pending_intent": "",
    "response": response,
}
```

避免不加区分地 `return state`：这会让节点的读写边界变模糊，也更容易覆盖其他节点的更新。

**自检**：为什么 `log` 会追加，而 `response` 通常是最后一次写入生效？

---

## 4. Node 与固定边：表达“一定会发生”

![节点与边](./assets/diagrams/02-nodes-edges.svg)

`app/agent/core/graph.py` 中的典型固定边：

```python
builder.add_edge(START, "intent_detector")
builder.add_edge("human_review", "refund_result")
builder.add_edge("shipping_service", END)
```

读法：

- 任何输入都先进 `intent_detector`。
- 人工审批结束后，一定进入 `refund_result`。
- 物流服务节点结束后，图执行结束。

**自检**：如果一条边需要 `if` 才能决定走不走，它还应该用普通 `add_edge` 吗？

---

## 5. 条件边：节点先算状态，路由函数只选方向

![条件分支](./assets/diagrams/03-conditional-branch.svg)

意图路由：

```python
def route_by_intent(state):
    return state["intent"]

builder.add_conditional_edges(
    "intent_detector",
    route_by_intent,
    {
        "shipping": "shipping_service",
        "refund": "refund_policy_check",
        "coupon": "coupon_service",
        "general": "general_service",
    },
)
```

退款子流程再根据 `refund_decision` 分为：

- `approve → refund_result`
- `reject → refund_result`
- `need_human → human_review`

这里的分工很重要：

- **Node** 负责业务判断并写入 State。
- **Route** 只读 State，返回已声明的分支 key。

**自检**：路由函数返回了 `manual_review`，但映射表只有 `need_human`，会发生什么？

---

## 6. 循环：必须有可验证的退出条件

![循环](./assets/diagrams/04-loop.svg)

LangGraph 可以用条件边回到之前的节点，形成图内循环。但本课电商 Demo 的“缺订单号后继续问”是 **CLI 外层多轮**，不是图内回边：

1. 业务节点缺凭证时写入 `pending_intent="refund"` 或 `"shipping"`。
2. CLI 保存 `pending_intent`，下一轮重新注入初始 State。
3. 用户只提供手机号时，意图节点沿用上轮意图。

不要把这两种循环混在一起。

| 循环类型 | 谁决定再来一次 | 必须有什么上限 |
|----------|----------------------|--------------------|
| 图内回边 | 条件路由 | 次数、截止时间、状态收敛或 `recursion_limit` |
| CLI 多轮 | 用户继续输入 | 超时、会话过期和清除策略 |

---

## 7. Checkpoint 与 thread_id：存的是哪一次执行

![Checkpoint](./assets/diagrams/05-checkpoint.svg)

```python
return builder.compile(checkpointer=InMemorySaver())

config = {"configurable": {"thread_id": "refund-review-42"}}
result = app.invoke(initial_state, config)
```

`thread_id` 是 checkpoint 的索引。恢复 interrupt 时必须使用同一个 `thread_id`，否则找不到原执行状态。

**必须区分**：

- `InMemorySaver` 只适合课堂、测试和单进程开发；进程结束后数据丢失。
- 生产需要持久化 checkpointer，并为业务会话生成稳定且不冲突的 thread ID。
- 不建议直接把 `user_id` 当作唯一 thread ID；同一用户可能有多个并发会话。

**自检**：为什么“同一用户”不等于“同一执行线程”？

---

## 8. 人机协作：interrupt 是暂停点，不是节点内 input()

![人机协作](./assets/diagrams/06-human-in-loop.svg)

节点内：

```python
def human_review(state):
    approved = interrupt({
        "action": "需要人工审批大额退款",
        "order_id": state["order_id"],
        "refund_amount": state["refund_amount"],
    })
    return {
        "refund_decision": "approve" if approved else "reject",
        "log": ["human_review: 已完成人工决策"],
    }
```

应用外层：

```python
result = app.invoke(initial_state, config)
if result.get("__interrupt__"):
    final = app.invoke(Command(resume=True), config)
```

三条硬规则：

1. 必须配置 checkpointer，resume 必须使用同一 `thread_id`。
2. interrupt 载荷应可序列化，且只包含审批所需的最少信息。
3. 恢复时，包含 `interrupt()` 的节点会从头执行；interrupt 之前的外部副作用必须幂等。

所以不应在 `interrupt()` 之前扣款、发货或发布内容，除非这些操作有可验证的幂等键与去重逻辑。

---

## 9. 电商 Demo：只顺着一条路读源码

项目根：`app/agent/`

```text
app/agent/
├── main.py
├── core/
│   ├── state.py       # State 与初始化
│   ├── routes.py      # 条件路由
│   └── graph.py       # 注册节点、连边、compile
├── nodes/
│   ├── intent.py      # 意图识别与实体抽取
│   ├── shipping.py    # 物流
│   ├── refund.py      # 退款策略、interrupt、结果
│   ├── coupon.py      # 优惠
│   └── general.py     # 通用回答
├── interface/
│   ├── cli.py         # 外层会话与 resume
│   └── session.py     # 环境和 thread config
├── service/
│   ├── llm.py
│   └── parser.py
└── data/
    └── orders.py
```

读一条物流路径：

1. `main.py` 进入 `run_chat()`。
2. `cli.py` 创建 State，调用 `app.invoke(...)`。
3. `intent.py` 写入 `intent="shipping"` 和 `order_id`。
4. `routes.py` 返回 `shipping`。
5. `shipping.py` 查 Mock 订单，写入 `response`。
6. 固定边进入 `END`，CLI 打印结果。

读一条大额退款路径：

```text
START
  → intent_detector
  → refund_policy_check
  → need_human
  → human_review [interrupt]
  → Command(resume=...)
  → refund_result
  → END
```

**学生不要一次打开所有文件。** 每次只选一条路，按“谁写了哪个 State 字段”向下追。

---

## 10. 动手验证

### 基础必做

| 输入 | 预期路径 | 你必须说明 |
|------|----------|----------------|
| `我的 A10001 到哪了` | intent → shipping → END | `order_id` 在哪里抽取，`response` 在哪里写入 |
| `A10002 我要退款` | intent → refund → reject → result | 哪条规则导致 reject |
| `A10001 我要退款 500` | intent → refund → need_human → interrupt | checkpoint 在 resume 前保存了什么 |
| `我要退款` → `13800138000` | 两轮 CLI 执行 | `pending_intent` 如何传到下一轮 |

### 课后练习

骨架在 `examples/exercises/`，参考答案在 `examples/exercises/练习参考.md`。

| 练习 | 目标 | 验收标准 |
|------|------|----------|
| A | 最小图 | 能说明 State、Node、START、END 各在哪 |
| B | 条件分支 | 路由返回值与映射 key 完全一致 |
| C | checkpoint | 两次调用使用正确的 `thread_id` |
| D | human-in-the-loop | 暂停载荷可见，resume 后结果正确 |
| E（挑战） | 新增投诉节点 | 先画 State 读写表，再改图，并补至少 3 条测试 |

---

## 11. 排错顺序

1. **命令目录**：电商 Demo 必须在 `lesson-3-2/app/agent` 运行。
2. **路由 key**：路由函数返回值是否存在于 `add_conditional_edges` 的映射中。
3. **State 读写**：上游节点是否真的写入了下游所需字段。
4. **resume 失败**：是否配置 checkpointer，是否使用同一 `thread_id`。
5. **循环不停**：退出条件是否可达，是否设置步数、超时或重试上限。
6. **LLM 意图异常**：先查 Key 与网络；无 Key 时确认日志显示规则回退。

---

## 12. 本课过关标准

不看课件，能回答以下问题：

1. 节点为什么通常返回增量 dict？
2. reducer 字段与普通字段的 merge 行为有什么不同？
3. 固定边与条件边分别适合什么场景？
4. `thread_id` 在 interrupt / resume 闭环中有什么作用？
5. 为什么 interrupt 之前的副作用要幂等？
6. 本课 Demo 的多轮补槽是图内循环还是 CLI 外层循环？

最后，选一条退款路径，画出“节点 → 读取字段 → 写入字段 → 下一分支”表。能独立画对并用日志验证，才算真正掌握。

## 延伸阅读

- LangGraph Graph API：<https://docs.langchain.com/oss/python/langgraph/graph-api>
- LangGraph Persistence：<https://docs.langchain.com/oss/python/langgraph/persistence>
- LangGraph Interrupts：<https://docs.langchain.com/oss/python/langgraph/interrupts>
