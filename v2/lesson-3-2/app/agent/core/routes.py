from core.state import CustomerServiceState
from typing import Literal

def route_by_intent(state: CustomerServiceState) -> Literal["shipping", "refund", "coupon", "general"]:
    return state["intent"]


def route_refund(state: CustomerServiceState) -> Literal["approve", "reject", "need_human"]:
    return state["refund_decision"]
