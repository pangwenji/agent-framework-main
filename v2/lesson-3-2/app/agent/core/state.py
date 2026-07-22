
from typing import TypedDict, Literal, Annotated
import operator


PendingIntent = Literal["", "shipping", "refund"]


class CustomerServiceState(TypedDict):
    # 使用 operator.add 让 log 在多节点中自动拼接
    log: Annotated[list[str], operator.add]
    user_input: str
    phone: str
    order_id: str
    intent: Literal["shipping", "general", "refund", "coupon"]
    response: str
    refund_decision: Literal["pending", "approve", "reject", "need_human"]
    refund_amount: float
    pending_intent: PendingIntent


def make_init_state(user_input: str, pending_intent: PendingIntent = "") -> CustomerServiceState:
    return {
        "log": [],
        "user_input": user_input,
        "order_id": "",
        "phone": "",
        "pending_intent": pending_intent,
        "intent": "general",
        "refund_amount": 0.0,
        "refund_decision": "pending",
        "response": "",
    }