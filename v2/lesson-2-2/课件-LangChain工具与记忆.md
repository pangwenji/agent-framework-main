# LangChain 工具与记忆 — 学习课件

对应：**Part 2 · 框架篇**。四个知识点：**`@tool`**、**工具定义**、**Memory 组件**、**多轮对话**。

**学习目标**：学完后，你应能手写一次完整的 `AIMessage.tool_calls → 执行工具 → ToolMessage → 模型最终回答` 闭环，并能用 `session_id` 验证两个会话的历史不串线。

---

## 1. `@tool` 装饰器

把 **普通 Python 函数** 包装成 LangChain 能识别、能交给模型做 **function calling** 的 **`BaseTool`**：

- 函数 **docstring** 会作为工具的 **自然语言描述**，帮助模型判断「该不该调用、何时调用」。
- **参数类型注解**（如 `a: int`）会参与生成 **JSON Schema**，供接口校验参数。

对照代码：`examples/references/01_tool_decorator.py`。

**自检**：若没有类型注解，工具的参数 Schema 会怎样？（应尽量写清注解与 docstring。）

---

## 2. 工具定义与 `bind_tools`

![工具调用闭环](./assets/diagrams/01-tool-loop.svg)

大家看这张图时先抓住闭环：模型只负责提出“我要调用什么”，真正去执行工具、再把结果送回来的，其实是外面的程序。

**定义**：工具 = 名称 + 描述 + 参数 Schema + 可调用逻辑。

**与模型协作的典型闭环**：

1. `llm.bind_tools([tool_a, tool_b])` 告知模型有哪些工具。
2. 用户对模型提问 → 模型可能返回 **`AIMessage.tool_calls`**（结构化：工具名 + 参数）。
3. 你在 Python 里 **执行**对应函数，把结果包成 **`ToolMessage`**（带 **`tool_call_id`**）追加进消息列表。
4. 再次调用模型，使其结合工具结果生成最终自然语言答案。

对照代码：`examples/references/02_bind_tools_loop.py`（精简循环，便于看清步骤）。

> 警惕误解：`bind_tools` 只是把工具 schema 提供给模型；模型返回的是“调用提议”，不是已执行的结果。鉴权、参数校验、审计和副作用仍由应用层负责。

**自检**：为什么 `ToolMessage` 必须带上 **`tool_call_id`**？（与模型发出的那次 tool_call 对齐，否则会拒答或报错。）

---

## 3. Memory 组件（对话记忆）

![消息历史与会话](./assets/diagrams/02-memory-session.svg)

这张图最想帮大家建立的感觉是：不是模型突然会记忆了，而是系统按 `session_id` 把同一会话的历史一轮一轮重新带回来。

课程中的 **Memory** 指：**把多轮对话消息存下来**，下次请求时 **再次注入上下文**，而不是每次都从零开始。

下面三个名字建议按 **「存什么 → 存在哪 → 谁在搬运」** 来记：

### `BaseChatMessageHistory` 做了什么？

它是 **聊天消息历史的抽象接口**（基类），约定了「历史」对外长什么样：

- 能 **`messages`**：读出当前会话里已保存的 **`BaseMessage` 列表**（`HumanMessage`、`AIMessage` 等）。
- 能 **`add_messages`**：把新的一轮（或多条）消息 **追加** 进存储；具体怎么落盘/怎么序列化由子类实现。
- 通常还有 **`clear`**：清空该会话历史。

**要点**：业务上要 **持久化到 Redis / SQL**，就写 **自己的** `BaseChatMessageHistory` 子类（或复用社区里现成的 Redis 等实现）；上层代码只依赖接口，不依赖「内存列表」。

### `InMemoryChatMessageHistory` 做了什么？

它是 **`BaseChatMessageHistory` 的内存实现**：内部就是一个 **Python 列表** 保存消息。

- **优点**：零依赖、适合课堂与单测，`invoke` 几次立刻能 `print` 出里子。
- **缺点**：**进程一退出历史就没了**；不能跨机、不能审计长期会话。

在本课参考脚本里，每个 `session_id` 对应 `_store` 里的 **一个** `InMemoryChatMessageHistory` 实例：

```python
_store: dict[str, InMemoryChatMessageHistory] = {}


def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in _store:
        _store[session_id] = InMemoryChatMessageHistory()
    return _store[session_id]


with_message_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)
```

### `RunnableWithMessageHistory` 做了什么？

它 **不替代模型**，也 **不手写拼消息列表**：它是一个 **`Runnable` 包装器**，在每次 `invoke` / `stream` 时替你做四件事（直觉即可）：

1. **读配置**：从 `config["configurable"]["session_id"]`（或你自定义的工厂配置）拿到 **会话键**。
2. **取历史桶**：调用你传入的 **`get_session_history(session_id)`**，拿到一个 **`BaseChatMessageHistory`**（这里是内存实现）。
3. **注入链入参**：把当前桶里的历史消息填进内部链路的 **`history`**（与下面 Prompt 里的 **`MessagesPlaceholder(variable_name="history")`** 对齐），再配上本轮用户输入 **`input`**，去跑 `chain`。
4. **写回历史**：本轮对话结束后，把 **本轮用户话 + 模型回复**（具体形式依包装逻辑）**追加** 进该会话的历史，以便 **下一次** `invoke` 自动带上。

因此：**`RunnableWithMessageHistory` = 「按 session 管理历史 + 自动注入/回写」**；**`InMemoryChatMessageHistory` = 其中一个简单的存储后端**。

对照代码：`examples/references/03_runnable_message_history.py`。

老文档里的 **`ConversationBufferMemory`** 可与「缓冲区里堆整段对话」类比理解；新代码里多用 **`RunnableWithMessageHistory`** + 显式 **`MessagesPlaceholder`**。

**自检**：`session_id` 通常对应产品里的什么？（同一用户、同一会话、同一浏览器 Tab 等，取决于业务。）

---

## 4. 多轮对话

多轮对话 = **同一逻辑会话** 内多次 `invoke`，且 **输入侧带上历史消息**。

使用 **`RunnableWithMessageHistory`** 时需注意：

- Prompt 里要有 **`MessagesPlaceholder(variable_name="history")`**（或与配置一致的变量名），与包装器里的 **`history_messages_key="history"`** 一致——否则历史 **无处可插**。
- `invoke` 时通过 **`config={"configurable": {"session_id": "..."}}`** 区分会话；包装器据此选择 **`get_session_history` 返回的** 那一个 **`BaseChatMessageHistory`**（本课为内存实现）。
- **`input_messages_key`**（如 `input`）与用户本轮输入字段一致。

**对照第 3 节**：第一次 `invoke` 后，**`RunnableWithMessageHistory`** 会把本轮对话写入该 `session_id` 的 **`InMemoryChatMessageHistory`**；第二次 `invoke` 同 `session_id` 时，**先读出** 再注入 **`history`**，模型才能答「刚才说过什么」。

对照代码：`examples/references/03_runnable_message_history.py`（两轮追问「刚才提到的内容」）。

---

## 练习（先复制参考脚本，再独立改写）

### 练习 A — 自定义 `@tool`

实现一个工具（示例：`get_fake_weather(city: str) -> str`），返回固定格式的模拟天气字符串；打印 `name`、`invoke` 结果。

- 起点：`examples/references/01_tool_decorator.py`

### 练习 B — `bind_tools` 循环

在参考 `02_bind_tools_loop.py` 的前提下，增加第二个工具（例如整数加法），让用户问题可触发其中任一工具。

- 起点：`examples/references/02_bind_tools_loop.py`

### 练习 C — 带 session 的多轮

使用 `RunnableWithMessageHistory`，同一 `session_id` 下先让用户「起一个昵称」，第二轮问「我刚才让你记住的昵称是什么？」

- 起点：`examples/references/03_runnable_message_history.py`

---

## 常见问题

1. **模型不调工具**：把任务说具体（「必须用工具计算」）；检查 docstring 是否清晰；可适当 **`temperature=0`**。  
2. **`tool_calls` 为空**：部分模型需明确数字场景；确认 **`bind_tools`** 已传入工具列表。  
3. **历史没带上**：检查 **`session_id`** 是否两次 `invoke` 一致；Prompt 是否包含 **`MessagesPlaceholder`**；`history_messages_key` 是否与占位符同名。  
4. **三者关系不清**：记住分工——**`BaseChatMessageHistory`** 定义「存取协议」，**`InMemoryChatMessageHistory`** 是内存版实现，**`RunnableWithMessageHistory`** 负责按 `session_id` **注入 + 回写**，不替你选存储介质。

---

## 延伸阅读

- LangChain Tools 概念：[Tools](https://docs.langchain.com/oss/python/langchain/tools/)  
- Runnable 与消息历史：[RunnableWithMessageHistory](https://python.langchain.com/api_reference/core/runnables/langchain_core.runnables.history.RunnableWithMessageHistory.html)

**过关标准**：能画出一次工具调用的消息顺序，说明 `tool_call_id` 的作用，并用两个不同 `session_id` 实测历史隔离。
