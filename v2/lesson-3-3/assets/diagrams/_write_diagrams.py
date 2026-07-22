#!/usr/bin/env python3
"""Write lesson-3-3 diagram SVGs as UTF-8."""

from __future__ import annotations

from pathlib import Path

DIR = Path(__file__).resolve().parent

DIAGRAMS: dict[str, str] = {
    "01-weather-agent.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="360" viewBox="0 0 1080 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">天气查询 Agent</title>
  <desc id="desc">用户提问，模型调用 get_weather，Observation 回填后生成回答。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .box { fill: #FFFFFF; stroke: #2563EB; stroke-width: 2; }
      .tool { fill: #ECFDF5; stroke: #059669; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 18px; font-weight: 700; }
      .sub { font-size: 16px; fill: #334155; }
      .arrow { stroke: #1D4ED8; stroke-width: 3; fill: none; marker-end: url(#arrow); }
    </style>
    <marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto">
      <path d="M0,0 L0,6 L9,3 z" fill="#1D4ED8" />
    </marker>
  </defs>
  <rect class="bg" width="1080" height="360" rx="24"/>
  <text class="text title" x="40" y="50">天气 Agent：一问一工具一再答</text>
  <rect class="box" x="60" y="120" width="140" height="56" rx="12"/>
  <text class="text label" x="95" y="153">用户</text>
  <rect class="box" x="280" y="120" width="140" height="56" rx="12"/>
  <text class="text label" x="315" y="153">LLM</text>
  <rect class="tool" x="500" y="120" width="180" height="56" rx="12"/>
  <text class="text label" x="535" y="153">get_weather</text>
  <rect class="box" x="760" y="120" width="140" height="56" rx="12"/>
  <text class="text label" x="795" y="153">回答</text>
  <path class="arrow" d="M200 148 H270"/>
  <path class="arrow" d="M420 148 H490"/>
  <path class="arrow" d="M680 148 H750"/>
  <text class="text sub" x="40" y="280">bind_tools + 循环，直到不再 tool_calls</text>
</svg>
""",
    "02-multi-tool.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="380" viewBox="0 0 1080 380" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">多工具协作</title>
  <desc id="desc">同一 Agent 绑定多个工具，模型按问题选择调用顺序。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .llm { fill: #EFF6FF; stroke: #2563EB; stroke-width: 2; }
      .tool { fill: #ECFDF5; stroke: #059669; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 17px; font-weight: 700; }
      .sub { font-size: 16px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="380" rx="24"/>
  <text class="text title" x="40" y="50">多工具：模型自己选 weather / calculator / time</text>
  <rect class="llm" x="400" y="100" width="280" height="100" rx="16"/>
  <text class="text label" x="500" y="140">LLM + bind_tools</text>
  <rect class="tool" x="80" y="240" width="200" height="56" rx="12"/>
  <text class="text label" x="120" y="273">get_weather</text>
  <rect class="tool" x="440" y="240" width="200" height="56" rx="12"/>
  <text class="text label" x="490" y="273">calculator</text>
  <rect class="tool" x="800" y="240" width="200" height="56" rx="12"/>
  <text class="text label" x="850" y="273">get_time</text>
  <text class="text sub" x="40" y="340">复杂问题常需多轮：查天气 -&gt; 计算 -&gt; 汇总</text>
</svg>
""",
    "03-error-handling.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="360" viewBox="0 0 1080 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">错误处理</title>
  <desc id="desc">工具异常捕获后写入 ToolMessage，模型可重试或换策略。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .ok { fill: #ECFDF5; stroke: #059669; stroke-width: 2; }
      .err { fill: #FEF2F2; stroke: #DC2626; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 17px; font-weight: 700; }
      .sub { font-size: 16px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="360" rx="24"/>
  <text class="text title" x="40" y="50">错误处理：异常 -&gt; Observation 文本，而非进程崩溃</text>
  <rect class="err" x="80" y="130" width="260" height="70" rx="12"/>
  <text class="text label" x="120" y="162">工具 raise</text>
  <text class="text sub" x="100" y="188">应用层 try/except</text>
  <rect class="ok" x="400" y="130" width="280" height="70" rx="12"/>
  <text class="text label" x="450" y="162">ToolMessage</text>
  <text class="text sub" x="420" y="188">工具执行失败: ...</text>
  <rect class="ok" x="740" y="130" width="260" height="70" rx="12"/>
  <text class="text label" x="790" y="162">模型改参重试</text>
  <text class="text sub" x="40" y="280">safe_tools=True 时 run_tool_loop 自动包装</text>
</svg>
""",
    "04-debugging.svg": """<?xml version="1.0" encoding="UTF-8"?>
<svg width="1080" height="360" viewBox="0 0 1080 360" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">
  <title id="title">调试技巧</title>
  <desc id="desc">打印每轮 messages、tool_call 与 Observation 便于排查。</desc>
  <defs>
    <style>
      .bg { fill: #F8FAFC; }
      .log { fill: #1E293B; stroke: #334155; stroke-width: 2; }
      .text { fill: #0F172A; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; }
      .title { font-size: 28px; font-weight: 700; }
      .mono { font-size: 15px; fill: #E2E8F0; font-family: Menlo, Monaco, monospace; }
      .sub { font-size: 16px; fill: #334155; }
    </style>
  </defs>
  <rect class="bg" width="1080" height="360" rx="24"/>
  <text class="text title" x="40" y="50">调试：verbose=debug 看每轮消息</text>
  <rect class="log" x="60" y="100" width="960" height="180" rx="12"/>
  <text class="mono" x="80" y="135">[1] HumanMessage: 杭州天气?</text>
  <text class="mono" x="80" y="165">[2] AIMessage tool_calls=[get_weather]</text>
  <text class="mono" x="80" y="195">[3] ToolMessage: 小雨 20°C</text>
  <text class="mono" x="80" y="225">[4] AIMessage: 杭州今天小雨...</text>
  <text class="text sub" x="40" y="310">对照 tool_call 与 Observation 是否一致</text>
</svg>
""",
}


def main() -> None:
    for name, content in DIAGRAMS.items():
        (DIR / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Wrote {DIR / name}")


if __name__ == "__main__":
    main()
