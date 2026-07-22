from pathlib import Path

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.output_parsers import StrOutputParser

_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=_ROOT / ".env")


prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "你是严谨的电商客服意图识别助手。\n"
            "候选意图：{candidate_intents}\n"
            "业务规则：{service_policy}\n"
            "请只输出一个主要意图，并用一句话说明判断依据。",
         ),
        ("human", "用户消息: {user_message}")
    ]
)

llm = ChatTongyi(model="qwen-plus")

chain = prompt | llm | StrOutputParser()

if __name__ == "__main__":
    result = chain.invoke(
        {
            "candidate_intents": "退款申请、催发货、投诉反馈、商品咨询、其他咨询",
            "service_policy": "必须只选一个最主要意图；如果信息不足，优先选择其他咨询；不要编造订单状态。",
            "user_message": "你们这个保温杯写着 24 小时保温，实际半天就凉了，这算质量问题吗？",
        }
    )
    print(result)
