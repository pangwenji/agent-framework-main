"""
练习 C：Function Calling 数据流

任务：在 STEPS 中按正确顺序填写 5 个步骤名称（从下列词中选，可重复检查）：
  用户消息 | LLM 返回 tool_calls | 应用执行 @tool | ToolMessage 回填 | 最终自然语言回答

提示：可参考 ../reference/03_function_calling.py 与课件配图。
"""

AVAILABLE = [
    "用户消息",
    "LLM 返回 tool_calls",
    "应用执行 @tool",
    "ToolMessage 回填",
    "最终自然语言回答",
]

STEPS: list[str] = [
    "TODO 步骤 1",
    "TODO 步骤 2",
    "TODO 步骤 3",
    "TODO 步骤 4",
    "TODO 步骤 5",
]


def main() -> None:
    print("Function Calling 数据流（你的排序）：")
    for i, step in enumerate(STEPS, start=1):
        print(f"  {i}. {step}")
    print("\n可选词：", " → ".join(AVAILABLE))


if __name__ == "__main__":
    main()
