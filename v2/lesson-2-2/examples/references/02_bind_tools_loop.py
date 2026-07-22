

from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from langchain_community.chat_models.tongyi import ChatTongyi


_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=_ROOT / ".env")


@tool
def multiply_integers(a: int, b: int) -> int:
    """计算两个整数相乘的结果。若用户问乘法或乘积，优先调用本工具。"""
    return a * b


def run_tool_loop(user_question: str, max_rounds: int = 4) -> str:
    llm = ChatTongyi(model="qwen-plus")
    tools = [multiply_integers]
    tool_map = {t.name: t for t in tools}
    bound = llm.bind_tools(tools)
    messages: list = [HumanMessage(user_question)]


    for _ in range(max_rounds):
        ai_msg: AIMessage = bound.invoke(messages)
        messages.append(ai_msg)

        if not getattr(ai_msg, "tool_calls", None):
            return str(ai_msg.content)

        for tc in ai_msg.tool_calls:
            name = tc["name"]
            args = tc["args"]
            selected = tool_map[name]
            result = selected.invoke(args)
            messages.append(
                ToolMessage(content=str(result), tool_call_id=tc["id"])
            )

    return "已达到最大工具循环次数。"




if __name__ == "__main__":
    answer = run_tool_loop("请你用工具算一下 12 乘以 9 等于多少，只给出最终结果一行数字。")
    print(answer)
