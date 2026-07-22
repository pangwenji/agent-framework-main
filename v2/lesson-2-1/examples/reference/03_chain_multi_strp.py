from pathlib import Path

from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough


_ROOT = Path(__file__).resolve().parents[2]


load_dotenv(_ROOT / ".env")

llm = ChatTongyi(model="qwen-plus")

prompt_signals = ChatPromptTemplate.from_template(
    """
        用户消息：{user_message}\n
        请抽取 3 类信号，并按固定格式输出：\n
        关键词：...\n
        情绪：...\n
        业务线索：...\n
        不要输出多余解释。
    """
)

signals_chain = prompt_signals | llm | StrOutputParser()



prompt_decision = ChatPromptTemplate.from_template(
    "你是电商客服路由助手。\n"
    "候选意图：退款申请、催发货、投诉反馈、商品咨询、其他咨询。\n"
    "用户消息：{user_message}\n"
    "抽取信号：\n{signals}\n"
    "请输出两行：\n"
    "意图判断：...\n"
    "路由建议：..."
)

multi_step = (
    RunnablePassthrough.assign(signals=signals_chain)
    | prompt_decision
    | llm
    | StrOutputParser()
)


if __name__ == "__main__":
    result = multi_step.invoke(
        {
            "user_message": "昨天申请退款到现在都没人处理，我真的很着急。",
        }
    )
    print(result)
