# Agent 实战与练习 — 讲稿版

## 开场

前两课：3-1 **Agent 概念**，3-2 **LangGraph 画图**。本课 **动手做**：天气 Agent、多工具、报错、调试。

强调：**执行权在应用**——工具假数据/真 API 都由你控制。

---

## 1. 天气 Agent

演示 `01_weather_agent.py` 或 Notebook §1。

问学生：输出里哪行是 Action，哪行是 Observation？

无 Key 跑离线示意。

---

## 2. 多工具

演示 §2 — 一题串 weather + calculator + time。

强调 **tool 描述** 和 **max_rounds**。

---

## 3. 错误处理

先讲「火星市」失败，再 `safe_tools=True` 看模型换杭州。

---

## 4. 调试

开 `verbose=debug`，带学生读 `[1] Human ... [3] ToolMessage`。

发 **调试清单**（课件第四节）。

---

## 下课三问

1. 为什么工具错误要回填？  
2. 多工具为何常要多轮？  
3. 如何发现模型没调工具却在瞎编天气？

---

## 作业

完成练习 A + D；有余力把 `get_weather` 换成真实 API（可选）。
