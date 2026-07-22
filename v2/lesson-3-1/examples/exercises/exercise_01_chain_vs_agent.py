"""
练习 A：判断 Chain 还是 Agent

任务：补全三个场景，分别标注更适合 Chain 还是 Agent，并写一句理由。

提示：可参考 ../reference/01_chain_vs_agent.py
"""

SCENARIOS: list[tuple[str, str, str]] = [
    (
        "发票 OCR 后，按固定字段映射写入数据库（字段集合不变）",
        "TODO: Chain 或 Agent",
        "TODO: 理由",
    ),
    (
        "开放域助手：可检索文档、可计算器、由模型决定何时结束",
        "TODO: Chain 或 Agent",
        "TODO: 理由",
    ),
    (
        "客服：先分类（退款/物流/咨询），再套用对应回复模板",
        "TODO: Chain 或 Agent",
        "TODO: 理由",
    ),
]


def main() -> None:
    print("场景 | 选型 | 理由")
    print("-" * 60)
    for scene, choice, reason in SCENARIOS:
        print(f"{scene}\n  → {choice}：{reason}\n")


if __name__ == "__main__":
    main()
