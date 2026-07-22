

from pathlib import Path


from dotenv import load_dotenv
from langchain_core.tools import tool


_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=_ROOT / ".env")


@tool
def multiply_integers(a: int, b: int) -> int:
    """计算两个整数相乘的结果。若用户问乘法或乘积，优先调用本工具。"""
    return a * b



if __name__ == "__main__":
    print("工具名称:", multiply_integers.name)
    print("工具描述:", multiply_integers.description)
    # 可在链外侧直接调用（不走模型）
    print("invoke({a:6,b:7}) =>", multiply_integers.invoke({"a": 6, "b": 7}))