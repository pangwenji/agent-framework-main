
from typing import Literal

from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field
from service.llm import build_llm, get_api_key
from service.parser import extract_order_id, extract_phone_number
from core.state import CustomerServiceState

IntentType = Literal["shipping", "refund", "coupon", "general"]



INTENT_SYSTEM_PROMPT = """你是电商客服意图分类器。根据用户输入，判断其主意图，只输出结构化结果。

可选意图：
- shipping：查物流、快递进度、发货状态、配送问题
- refund：退款、退货、换货、商品质量问题、不想要了
- coupon：优惠券、折扣、满减、活动价
- general：问候、店铺信息、无法归入以上三类的其他咨询
"""

class IntentResult(BaseModel):
    intent: IntentType = Field(description="用户主意图")
    reason: str = Field(description="一句话分类理由")


def _detect_intent_by_llm(user_input: str) -> IntentResult:
    llm = build_llm().with_structured_output(IntentResult)
    return llm.invoke([
        SystemMessage(content=INTENT_SYSTEM_PROMPT),
        HumanMessage(content=user_input),
    ])


def _detect_intent_by_rules(user_input: str) -> IntentType:
    text = user_input.lower()
    if any(word in text for word in ["物流", "快递", "发货", "配送", "到哪"]):
        return "shipping"
    if any(word in text for word in ["退款", "退货", "换货", "质量问题", "不想要"]):
        return "refund"
    if any(word in text for word in ["优惠券", "优惠", "折扣", "满减", "活动价"]):
        return "coupon"
    return "general"

def detect_intent(state: CustomerServiceState)  -> dict:
    user_input = state.get("user_input")
    order_id = extract_order_id(user_input)
    phone = extract_phone_number(user_input)
    pending_intent = state.get("pending_intent")

    if get_api_key():
        try:
            result = _detect_intent_by_llm(user_input)
            intent = result.intent
            log = f"intent_detector(llm) -> {intent} ({result.reason})"
        except Exception as exc:  # 课堂环境网络失败时可继续验证图逻辑
            intent = _detect_intent_by_rules(user_input)
            log = f"intent_detector(rules, llm_fallback={type(exc).__name__}) -> {intent}"
    else:
        intent = _detect_intent_by_rules(user_input)
        log = f"intent_detector(rules) -> {intent}"

    # 多轮补槽：上轮追问了凭证，本轮只给订单号/手机号时，沿用上轮意图
    if pending_intent and (order_id or phone):
        intent = pending_intent
        log = f"{log} -> followup({pending_intent})"


    return {
        "log": [log],
        "intent": intent,

        "order_id": order_id,
        "phone": phone,
    }
