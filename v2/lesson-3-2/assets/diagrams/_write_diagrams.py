#!/usr/bin/env python3
"""Write lesson-3-2 diagram SVGs as UTF-8."""

from __future__ import annotations

from pathlib import Path

DIR = Path(__file__).resolve().parent

DIAGRAMS: dict[str, str] = {
    "01-state-graph.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="360" viewBox="0 0 1080 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">StateGraph 概念</title>
  <desc id="desc">StateGraph 用共享 State 连接各节点，compile 后可 invoke。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .box { fill: #FFFFFF; stroke: #2563EB; stroke-width: 2; }
      .state { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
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
  <rect class="bg" width="1080" height="360" rx="24"/>
  <text class="text title" x="40" y="50">StateGraph：共享 State + 可编译执行</text>
  <rect class="state" x="420" y="70" width="240" height="80" rx="16"/>
  <text class="text label" x="480" y="115">State</text>
  <text class="text sub" x="448" y="138">log / score / ...</text>
  <rect class="box" x="120" y="200" width="140" height="64" rx="12"/>
  <text class="text label" x="155" y="238">node A</text>
  <rect class="box" x="470" y="200" width="140" height="64" rx="12"/>
  <text class="text label" x="505" y="238">node B</text>
  <rect class="box" x="820" y="200" width="140" height="64" rx="12"/>
  <text class="text label" x="865" y="238">END</text>
  <path class="arrow" d="M260 232 H460"/>
  <path class="arrow" d="M610 232 H810"/>
  <text class="text sub" x="40" y="320">builder: add_node / add_edge -&gt; compile() -&gt; invoke()</text>
</svg>
""",
    "02-nodes-edges.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="320" viewBox="0 0 1080 320" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">节点与边</title>
  <desc id="desc">add_node 注册计算单元，add_edge 描述固定流转顺序。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .node { fill: #FFFFFF; stroke: #2563EB; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 18px; font-weight: 700; }
      .arrow { stroke: #059669; stroke-width: 3; fill: none; marker-end: url(#arrow); }
    </style>
    <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">
      <path d="M0,0 L0,6 L9,3 z" fill="#059669" />
    </marker>
  </defs>
  <rect class="bg" width="1080" height="320" rx="24"/>
  <text class="text title" x="40" y="48">节点与边：拓扑由开发者画死</text>
  <rect class="node" x="80" y="120" width="150" height="56" rx="12"/>
  <text class="text label" x="120" y="153">parse</text>
  <rect class="node" x="320" y="120" width="150" height="56" rx="12"/>
  <text class="text label" x="355" y="153">enrich</text>
  <rect class="node" x="560" y="120" width="150" height="56" rx="12"/>
  <text class="text label" x="595" y="153">format</text>
  <path class="arrow" d="M230 148 H310"/>
  <path class="arrow" d="M470 148 H550"/>
  <text class="text label" x="40" y="250" fill="#334155">边 = 无条件跳转；适合 ETL / 固定流水线</text>
</svg>
""",
    "03-conditional-branch.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="400" viewBox="0 0 1080 400" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">条件分支</title>
  <desc id="desc">add_conditional_edges 根据路由函数返回值选择下一节点。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .node { fill: #FFFFFF; stroke: #2563EB; stroke-width: 2; }
      .diamond { fill: #FEF3C7; stroke: #D97706; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 17px; font-weight: 700; }
      .sub { font-size: 16px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="400" rx="24"/>
  <text class="text title" x="40" y="50">条件分支：route(state) 决定下一跳</text>
  <rect class="node" x="80" y="140" width="120" height="56" rx="12"/>
  <text class="text label" x="115" y="173">grade</text>
  <polygon class="diamond" points="320,168 400,120 480,168 400,216"/>
  <text class="text label" x="365" y="173">score?</text>
  <rect class="node" x="560" y="100" width="120" height="56" rx="12"/>
  <text class="text label" x="595" y="133">pass</text>
  <rect class="node" x="560" y="200" width="120" height="56" rx="12"/>
  <text class="text label" x="590" y="233">retry</text>
  <text class="text sub" x="40" y="320">add_conditional_edges(node, router, mapping)</text>
</svg>
""",
    "04-loop.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="380" viewBox="0 0 1080 380" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">循环</title>
  <desc id="desc">条件边指回前序节点形成循环，直到路由函数返回结束。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .node { fill: #FFFFFF; stroke: #2563EB; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 18px; font-weight: 700; }
      .loop { stroke: #059669; stroke-width: 2.5; fill: none; stroke-dasharray: 8 5; marker-end: url(#arrow); }
    </style>
    <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">
      <path d="M0,0 L0,6 L9,3 z" fill="#059669" />
    </marker>
  </defs>
  <rect class="bg" width="1080" height="380" rx="24"/>
  <text class="text title" x="40" y="50">循环：条件边指回 work，满足次数后 END</text>
  <rect class="node" x="400" y="140" width="160" height="64" rx="14"/>
  <text class="text label" x="450" y="178">work</text>
  <path class="loop" d="M 480 204 L 480 280 L 280 280 L 280 172 L 400 172"/>
  <text class="text label" x="40" y="320" fill="#334155">务必设 max_rounds / 退出条件，防止死循环</text>
</svg>
""",
    "05-checkpoint.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="360" viewBox="0 0 1080 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">断点续跑</title>
  <desc id="desc">Checkpointer 按 thread_id 持久化状态，invoke(None) 可继续执行。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .store { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
      .run { fill: #ECFDF5; stroke: #059669; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 18px; font-weight: 700; }
      .sub { font-size: 16px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="360" rx="24"/>
  <text class="text title" x="40" y="50">断点续跑：checkpointer + thread_id</text>
  <rect class="run" x="80" y="120" width="200" height="72" rx="14"/>
  <text class="text label" x="130" y="162">invoke #1</text>
  <rect class="store" x="400" y="110" width="280" height="92" rx="14"/>
  <text class="text label" x="455" y="150">InMemorySaver</text>
  <text class="text sub" x="420" y="178">get_state / snapshot</text>
  <rect class="run" x="800" y="120" width="200" height="72" rx="14"/>
  <text class="text label" x="850" y="162">invoke(None)</text>
  <text class="text sub" x="40" y="280">config = {&quot;configurable&quot;: {&quot;thread_id&quot;: &quot;...&quot;}}</text>
</svg>
""",
    "06-human-in-loop.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="400" viewBox="0 0 1080 400" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">人机协作</title>
  <desc id="desc">interrupt 暂停图执行，Command(resume) 带入人工决策后继续。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .auto { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
      .human { fill: #FEF3C7; stroke: #D97706; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 18px; font-weight: 700; }
      .sub { font-size: 16px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="400" rx="24"/>
  <text class="text title" x="40" y="50">人机协作：interrupt() + Command(resume=...)</text>
  <rect class="auto" x="80" y="130" width="160" height="56" rx="12"/>
  <text class="text label" x="120" y="163">draft</text>
  <rect class="human" x="320" y="120" width="200" height="76" rx="12"/>
  <text class="text label" x="360" y="155">human_review</text>
  <text class="text sub" x="335" y="178">interrupt 等人审批</text>
  <rect class="auto" x="600" y="130" width="160" height="56" rx="12"/>
  <text class="text label" x="640" y="163">publish</text>
  <text class="text sub" x="40" y="320">必须启用 checkpointer；节点会重跑，注意副作用</text>
</svg>
""",
}


def main() -> None:
    for name, content in DIAGRAMS.items():
        path = DIR / name
        path.write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
