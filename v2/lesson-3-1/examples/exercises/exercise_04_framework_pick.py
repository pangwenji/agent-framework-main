"""
练习 D：框架选型

任务：为下面两个场景各写一行「推荐框架 + 一句理由」。

提示：可运行 ../reference/04_framework_compare.py 对照表格。
"""

CASES: list[tuple[str, str, str]] = [
    (
        "企业内部制度问答（已有向量库，流程固定为：检索 → 生成）",
        "TODO 框架",
        "TODO 理由",
    ),
    (
        "多角色协作写周报（研究员、写手、审稿人分工对话）",
        "TODO 框架",
        "TODO 理由",
    ),
]


def main() -> None:
    for scene, framework, reason in CASES:
        print(f"场景：{scene}")
        print(f"  推荐：{framework}")
        print(f"  理由：{reason}\n")


if __name__ == "__main__":
    main()
