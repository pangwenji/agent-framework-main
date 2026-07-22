
from pathlib import Path

from dotenv import load_dotenv

from langchain_core.prompts import ChatPromptTemplate

from langchain_community.chat_models.tongyi import ChatTongyi

from langchain_core.output_parsers import StrOutputParser


_ROOT_DIR = Path(__file__).resolve().parents[2]



load_dotenv(_ROOT_DIR / ".env")


# 1. 构建 Prompt
prompt = ChatPromptTemplate.from_messages((
    [
        (
            "system",
            "你是电商客服意图识别助手。"
            "请只从以下意图中选择一个：申请退款、催发货、投诉反馈、商品咨询。"
            "输出格式：意图：<类别>；原因：<一句话原因>"
         ),
        (
            "human",
            "用户消息：{user_message}"
        )
    ]
))


# 2. 初始化大模型

llm = ChatTongyi(model="qwen-plus", temperature=0.2)


# 构建 lcel 链
chain = (prompt | llm | StrOutputParser())


if __name__ == "__main__":
    out = chain.invoke({
        "user_message": "买错了，我想要退款"
    })


    print(out)
