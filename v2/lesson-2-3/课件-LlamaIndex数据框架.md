# LlamaIndex 数据框架 — 学习课件

对应：**Part 2 · 框架篇**。四个知识点：**Document / Node**、**VectorStoreIndex**、**QueryEngine**、**分块策略**。

**学习目标**：学完后，你应能用自己的话解释 `Document → Node → VectorStoreIndex → QueryEngine` 的数据流，并能判断一次问答失败更可能出在分块、召回还是生成。

**建议学法**：本课的可运行内容集中在 `examples/references/01.ipynb`；课件中的“对照代码”均指向该 Notebook 的对应小节。

---

## 1. Document 与 Node

![RAG 数据框架](./assets/diagrams/01-rag-data-flow.svg)

大家先顺着这张图建立一个整体印象：原始资料不是直接拿来问答的，它要先变成可检索的片段，再进入索引，后面才能被稳定召回。

在 LlamaIndex 里，可以先把原始资料看成 **`Document`**，再把真正参与检索的细粒度片段看成 **`Node`**。

- **`Document`**：更接近“原始材料容器”。它可以是一段文本、一篇说明文、一个文件的内容，也可以带上 `metadata`。
- **`Node`**：更接近“可索引、可检索、可嵌入”的最小工作单元。通常会由 `Document` 经过切分得到。
- **为什么要有 Node**：如果直接对整篇长文做检索，命中粒度太粗；拆成 Node 后，召回会更细、更容易定位答案来源。

心智模型可以记成：**Document 是资料层，Node 是检索层。**

对照代码：`examples/references/01.ipynb` 的 **① Document / Node**。

**自检**：为什么在检索阶段，系统更常围绕 Node 检索，而不是把整篇 Document 原样拿去比相似度？

---

## 2. 分块策略

把 `Document` 切成 `Node` 时，核心就在 **分块策略**。最常见的两个参数是：

- **`chunk_size`**：每块大约多大。
- **`chunk_overlap`**：相邻块保留多少重叠内容。

直觉上：

- **块太大**：一次召回带上很多不相关内容，噪声更大。
- **块太小**：语义容易断裂，回答会碎，关键上下文可能被拆散。
- **有 overlap**：相邻块之间保留一点上下文，减少“句子刚好被切断”的问题。

所以分块没有绝对最优值，只有**更适合当前资料类型**的配置。FAQ、制度文档、教程、长论文，它们的最佳切法都可能不同。

对照代码：`examples/references/01.ipynb` 的 **② 分块参数**。

**自检**：为什么 `chunk_overlap` 往往不是浪费，而是在用少量重复换更稳定的语义连续性？

---

## 3. VectorStoreIndex

当资料被切成 Node 之后，下一步就是让它们进入 **向量索引**。

最小流程可以理解为：

1. 准备 `Document`。
2. 按分块策略生成 `Node`。
3. 对每个 Node 计算 embedding。
4. 把这些向量组织成 **`VectorStoreIndex`**。

这里最关键的是：

- **Embedding 模型负责“算相似度空间里的位置”**。
- **索引负责“把这些位置组织起来，供检索使用”**。

因此，建索引更像一次**预处理**，不是直接问答。真正提问通常发生在后面的 QueryEngine 阶段。

教学上，最方便的入口是：

- `VectorStoreIndex.from_documents(...)`

它会把“切块 + 嵌入 + 建索引”这几步串起来，让你先看到最小闭环。

对照代码：`examples/references/01.ipynb` 的 **③ VectorStoreIndex**。

**自检**：在“Document → Index”的过程中，真正计算量最大的通常是哪一步，为什么？

---

## 4. QueryEngine

![QueryEngine 查询流程](./assets/diagrams/02-query-engine-flow.svg)

看这张图时大家先记住顺序一定是“先检索，再生成”，模型不是凭空作答，而是先拿到命中的上下文，再基于这些内容组织答案。

有了索引之后，就可以把它转成 **`QueryEngine`**：

- 常见入口：`index.as_query_engine()`

它背后的典型链路可以概括成：

1. 把用户问题转成 query embedding。
2. 在索引中找最相似的若干 Node。
3. 把这些 Node 作为上下文交给 LLM。
4. 由 LLM 生成最终回答。

这也是为什么 RAG 和“把全文直接扔给模型”不一样：

- 直接喂全文：上下文长、噪声多、成本高。
- 先检索后生成：只把更相关的片段送给模型，效率和可解释性都更好。

常见可调参数：

- **`similarity_top_k`**：取回多少个最相关的 Node。
  - 太小：可能漏掉关键上下文。
  - 太大：可能引入过多噪声。

对照代码：`examples/references/01.ipynb` 的 **④ QueryEngine**。

**自检**：为什么同一个问题在不同 `similarity_top_k` 下，回答质量可能不同？

---

## 练习（先做再看参考）

请在 Notebook 中新建代码格完成下列任务；先不看原小节的输出，完成后再对照。

### 练习 A — 看懂 Document 与 Node

给定一段课程介绍文本：

1. 创建一个 `Document`
2. 用分块器切成多个 Node
3. 打印每个 Node 的前若干字符与 metadata

- 验收：输出 Node 数量，并从 metadata 中找到它与原 Document 的关联。

### 练习 B — 比较分块策略

用同一段较长文本，至少比较两组 chunk 参数，观察：

- Node 数量变化
- 每块边界变化
- 哪种更适合“问答式资料”

- 验收：记录两组参数产生的 Node 数量，并用一句话解释取舍。

### 练习 C — 构建最小索引

使用给定的 2~3 段短文本，构建 `VectorStoreIndex`，并打印：

- 文档数
- 切出的 Node 数
- 索引构建完成提示

- 验收：说明“原始 Document 数”和“索引中 Node 数”为什么可能不同。

### 练习 D — 发起查询

基于已有索引创建 `QueryEngine`，设置 `similarity_top_k`，回答一个命中问题；再试一个资料中没有的问题，观察输出表现。

- 验收：同时查看回答和来源 Node；对资料外问题，不能只根据回答语气判断是否可信。

---

## 常见问题

1. **明明资料里有内容，为什么没答出来？**  
   先怀疑召回没命中正确 Node，再考虑模型生成能力；很多时候问题不在“模型不会”，而在“相关片段没取回来”。

2. **什么时候该调分块，什么时候该调模型？**  
   如果来源片段明显不对，先调分块或检索参数；如果来源片段对，但回答表达差，再考虑模型能力。

3. **为什么还要 Embedding，不能只靠 LLM 吗？**  
   Embedding 负责把文本映射到相似度空间，方便检索；LLM 负责读上下文并组织回答，二者分工不同。

4. **Node 和 Chunk 是同一个概念吗？**  
   在入门语境里可以近似理解为“切出来的一块”；更严格地说，Chunk 更强调切分结果，Node 更强调框架中的数据对象。

---

## 延伸阅读

- LlamaIndex VectorStoreIndex 指南：<https://developers.llamaindex.ai/python/framework/module_guides/indexing/vector_store_index/>
- LlamaIndex Querying 概览：<https://docs.llamaindex.ai/en/stable/understanding/querying/querying/>
- DashScope Embeddings 示例：<https://developers.llamaindex.ai/python/examples/embeddings/dashscope_embeddings/>
- DashScope LLM API：<https://developers.llamaindex.ai/python/framework-api-reference/llms/dashscope/>

**过关标准**：你能在不看课件的情况下画出建库和查询两条流程，并用实验解释 `similarity_top_k` 过小与过大各会造成什么问题。
