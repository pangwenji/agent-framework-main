"""
练习 B：读 ReAct 轨迹

任务：运行 ../reference/02_react_loop.py（或 Notebook §2），
在 TRACE 里把 TODO 改成：Thought | Action | Observation | FinalAnswer | Other

提示：带 [Action] / [Observation] 前缀的行最容易辨认。
"""

TRACE: list[tuple[str, str]] = [
    ("TODO", "--- 第 1 轮 ---"),
    ("TODO", "[Action] multiply({'a': 23, 'b': 17})"),
    ("TODO", "[Observation] 391"),
    ("TODO", "[Action] add({'a': 391, 'b': 49})"),
    ("TODO", "[Observation] 440"),
    ("TODO", "[Observation] 无工具调用，模型给出 Final Answer"),
    ("TODO", "  回答: 440"),
]


def main() -> None:
    for label, line in TRACE:
        print(f"{label:14} | {line}")


if __name__ == "__main__":
    main()
