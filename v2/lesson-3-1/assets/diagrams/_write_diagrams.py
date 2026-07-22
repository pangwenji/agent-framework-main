#!/usr/bin/env python3
"""Write lesson-3-1 diagram SVGs as UTF-8 (run from repo: uv run python assets/diagrams/_write_diagrams.py)."""

from __future__ import annotations

from pathlib import Path

DIR = Path(__file__).resolve().parent

DIAGRAMS: dict[str, str] = {
    "01-chain-vs-agent.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="400" viewBox="0 0 1080 400" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">Chain 与 Agent 对比</title>
  <desc id="desc">Chain 由开发者写死步骤顺序；Agent 由模型决定是否调用工具并循环至结束。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .chain { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
      .agent { fill: #ECFDF5; stroke: #059669; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 22px; font-weight: 700; }
      .sub { font-size: 17px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="400" rx="24"/>
  <text class="text title" x="40" y="50">Chain vs Agent：谁决定「下一步」</text>

  <rect class="chain" x="40" y="85" width="480" height="280" rx="16"/>
  <text class="text label" x="200" y="125">Chain（链）</text>
  <text class="text sub" x="58" y="168">步骤写死：A -&gt; B -&gt; C -&gt; 输出</text>
  <text class="text sub" x="58" y="205">开发者在代码里定顺序</text>
  <text class="text sub" x="58" y="242">适合：流程稳定、格式固定</text>
  <text class="text sub" x="58" y="310">例：先抽关键词，再写摘要</text>

  <rect class="agent" x="560" y="85" width="480" height="280" rx="16"/>
  <text class="text label" x="720" y="125">Agent（智能体）</text>
  <text class="text sub" x="578" y="168">模型选择：调工具 / 直接回答</text>
  <text class="text sub" x="578" y="205">循环直到不再 tool_calls</text>
  <text class="text sub" x="578" y="242">适合：开放任务、需查算</text>
  <text class="text sub" x="578" y="310">需控：轮次、权限、成本</text>
</svg>
""",
    "02-react-loop.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="440" viewBox="0 0 1080 440" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">ReAct 循环</title>
  <desc id="desc">Thought、Action、Observation 交替，直到给出 Final Answer；现代 API 常用 tool calling 表达 Action。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .box { fill: #FFFFFF; stroke: #2563EB; stroke-width: 2; }
      .accent { fill: #DBEAFE; stroke: #2563EB; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 20px; font-weight: 700; }
      .sub { font-size: 17px; fill: #334155; }
      .arrow { stroke: #059669; stroke-width: 3; fill: none; marker-end: url(#arrow); }
      .loop { stroke: #059669; stroke-width: 2.5; fill: none; stroke-dasharray: 8 5; }
    </style>
    <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">
      <path d="M0,0 L0,6 L9,3 z" fill="#059669" />
    </marker>
  </defs>
  <rect class="bg" width="1080" height="440" rx="24"/>
  <text class="text title" x="40" y="50">ReAct：Thought -&gt; Action -&gt; Observation -&gt; 终答</text>

  <rect class="accent" x="80" y="110" width="160" height="72" rx="14"/>
  <text class="text label" x="118" y="155">用户问题</text>

  <rect class="box" x="320" y="100" width="200" height="64" rx="12"/>
  <text class="text label" x="365" y="140">Thought</text>
  <text class="text sub" x="338" y="168">推理：下一步做什么</text>

  <rect class="box" x="320" y="190" width="200" height="64" rx="12"/>
  <text class="text label" x="372" y="230">Action</text>
  <text class="text sub" x="328" y="258">调用工具（tool_calls）</text>

  <rect class="box" x="320" y="280" width="200" height="64" rx="12"/>
  <text class="text label" x="345" y="320">Observation</text>
  <text class="text sub" x="338" y="348">工具返回结果</text>

  <rect class="accent" x="620" y="190" width="220" height="72" rx="14"/>
  <text class="text label" x="655" y="235">Final Answer</text>

  <path class="arrow" d="M240 146 H310"/>
  <path class="arrow" d="M420 164 L420 190"/>
  <path class="arrow" d="M420 254 L420 280"/>
  <path class="arrow" d="M520 312 L600 226"/>
  <path class="loop" d="M 420 344 L 420 390 L 260 390 L 260 132 L 320 132"/>

  <text class="text sub" x="40" y="410">现代实现：bind_tools 解析 Action，比纯文本 Action: 更稳。</text>
</svg>
""",
    "03-function-calling.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="400" viewBox="0 0 1080 400" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">Function Calling 流程</title>
  <desc id="desc">模型根据 tools schema 返回 tool_calls；应用层执行工具后以 ToolMessage 回填。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .llm { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
      .rt { fill: #ECFDF5; stroke: #059669; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 20px; font-weight: 700; }
      .sub { font-size: 17px; fill: #334155; }
      .arrow { stroke: #1D4ED8; stroke-width: 4; fill: none; marker-end: url(#arrow); }
    </style>
    <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">
      <path d="M0,0 L0,6 L9,3 z" fill="#1D4ED8" />
    </marker>
  </defs>
  <rect class="bg" width="1080" height="400" rx="24"/>
  <text class="text title" x="40" y="50">Function Calling：schema -&gt; tool_calls -&gt; 执行 -&gt; 回填</text>

  <rect class="llm" x="40" y="95" width="300" height="240" rx="16"/>
  <text class="text label" x="130" y="135">LLM</text>
  <text class="text sub" x="58" y="175">输入：用户消息 + tools schema</text>
  <text class="text sub" x="58" y="210">输出：tool_calls（函数名 + JSON 参数）</text>
  <text class="text sub" x="58" y="280">模型只「提议」，不真正执行</text>

  <rect class="rt" x="400" y="120" width="280" height="70" rx="12"/>
  <text class="text label" x="455" y="162">应用层 @tool</text>
  <text class="text sub" x="418" y="188">你的 Python 真正执行</text>

  <rect class="rt" x="400" y="230" width="280" height="70" rx="12"/>
  <text class="text label" x="448" y="272">ToolMessage 回填</text>
  <text class="text sub" x="418" y="298">把结果塞回对话历史</text>

  <rect class="llm" x="760" y="165" width="260" height="100" rx="16"/>
  <text class="text label" x="830" y="210">最终自然语言回答</text>

  <path class="arrow" d="M340 155 H390"/>
  <path class="arrow" d="M340 265 H390"/>
  <path class="arrow" d="M680 265 H750"/>
  <path class="arrow" d="M680 155 L730 155 L730 215 H760"/>

  <text class="text sub" x="40" y="370">执行权在应用侧：权限、审计、限流、防注入。</text>
</svg>
""",
    "04-framework-compare.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="360" viewBox="0 0 1080 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">Agent 框架对比</title>
  <desc id="desc">LangChain、LlamaIndex、AutoGen、CrewAI 等框架的擅长方向与本课程对应关系。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .row { fill: #FFFFFF; stroke: #E2E8F0; stroke-width: 1; }
      .row-accent { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .head { font-size: 18px; font-weight: 700; fill: #1E40AF; }
      .cell { font-size: 16px; fill: #334155; }
      .note { font-size: 17px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="360" rx="24"/>
  <text class="text title" x="40" y="48">框架选型（课堂记忆版）</text>

  <text class="text head" x="50" y="95">框架</text>
  <text class="text head" x="280" y="95">擅长</text>
  <text class="text head" x="520" y="95">Agent 能力</text>
  <text class="text head" x="800" y="95">本课程</text>

  <rect class="row-accent" x="40" y="110" width="1000" height="48" rx="8"/>
  <text class="text cell" x="50" y="142">LangChain / LangGraph</text>
  <text class="text cell" x="280" y="142">LCEL、工具、图编排</text>
  <text class="text cell" x="520" y="142">bind_tools、状态图 Agent</text>
  <text class="text cell" x="800" y="142">本课主框架</text>

  <rect class="row" x="40" y="168" width="1000" height="48" rx="8"/>
  <text class="text cell" x="50" y="200">LlamaIndex</text>
  <text class="text cell" x="280" y="200">RAG、索引、数据框架</text>
  <text class="text cell" x="520" y="200">Workflow、FunctionAgent</text>
  <text class="text cell" x="800" y="200">lesson-2-3 / 2-4</text>

  <rect class="row" x="40" y="226" width="1000" height="48" rx="8"/>
  <text class="text cell" x="50" y="258">AutoGen / CrewAI</text>
  <text class="text cell" x="280" y="258">多 Agent 角色协作</text>
  <text class="text cell" x="520" y="258">对话编排、任务分工</text>
  <text class="text cell" x="800" y="258">概念了解</text>

  <text class="text note" x="40" y="320">固定流程用 Chain；要工具多轮用 Agent；重度 RAG 常配 LlamaIndex。</text>
</svg>
""",
}


def main() -> None:
    for name, content in DIAGRAMS.items():
        path = DIR / name
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
