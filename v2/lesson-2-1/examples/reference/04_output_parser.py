from pathlib import Path


from dotenv import load_dotenv
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate


_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_ROOT / ".env")


class ServiceIntentResult(BaseModel):
    """客服意图识别的结构化结果"""

    intent: str = Field(description="主要意图，例如退款申请、催发货、投诉反馈、商品咨询")
    urgency: str = Field(description="紧急程度，例如高、中、低")
    sentiment: str = Field(description="用户情绪，例如平静、不满、愤怒")
    route_to: str = Field(description="建议路由对象，例如售后、物流、售前、人工客服")
    reply_strategy: str = Field(description="一句话回复策略")


llm = ChatTongyi(model="qwen-plus")


def demo_json_parser():
    parser = JsonOutputParser(pydantic_object=ServiceIntentResult)
    prompt = ChatPromptTemplate.from_template(
        "你是客服意图识别助手。\n"
        "请分析下面这条用户消息，并严格输出合法 JSON，不要 Markdown 代码围栏。\n"
        "用户消息：{user_message}\n"
        "{format_instructions}"
    ).partial(format_instructions=parser.get_format_instructions())

    chain = prompt | llm | parser


    print("--- JsonOutputParser → dict → Pydantic ---")
    data: dict = chain.invoke(
        {"user_message": "这都三天了还没发货，我下周就要用了，能不能尽快帮我处理？"}
    )
    print(data)

    validated = ServiceIntentResult.model_validate(data)
    print(validated)



if __name__ == "__main__":
    demo_json_parser()
