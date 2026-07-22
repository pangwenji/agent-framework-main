from langgraph.types import interrupt

from core.state import CustomerServiceState
from data.orders import ORDER_DB
from service.parser import extract_refund_amount

def refund_policy_check(state: CustomerServiceState) -> dict:

    order_id = (state.get("order_id") or "").upper()
    phone = state.get("phone") or ""

    if not order_id and not phone:
        return {
            "log": ["refund_policy_check: 缺少查询凭证 -> reject"],
            "pending_intent": "refund",
            "refund_decision": "reject",
            "response": "为了保护隐私，请先提供订单号或下单手机号，我再为你发起退款流程。",
        }


    order = ORDER_DB.get(order_id) if order_id else None
    resolved_order_id = order_id

    if order and phone and order.get("phone") != phone:
        return {
            "log": ["refund_policy_check: 订单号与手机号不匹配 -> reject"],
            "pending_intent": "refund",
            "refund_decision": "reject",
            "response": "你提供的订单号与手机号不匹配，请核对后重试。",
        }


    if not order and phone:
        for oid, item in ORDER_DB.items():
            if item.get("phone") == phone:
                order = item
                resolved_order_id = oid
                break

    if not order:
        return {
            "log": ["refund_policy_check: 未找到订单 -> reject"],
            "pending_intent": "refund",
            "refund_decision": "reject",
            "response": "未找到匹配订单，无法发起退款。",
        }

    refund_amount = extract_refund_amount(state.get("user_input"), fallback=order["amount"])


    if order["status"] == "待发货":
        return {
            "log": ["refund_policy_check: 待发货 -> approve"],
            "pending_intent": "",
            "order_id": resolved_order_id,
            "refund_amount": refund_amount,
            "refund_decision": "approve",
        }

    if order["days_since_delivery"] > 7:
        return {
            "log": ["refund_policy_check: 超过 7 天 -> reject"],
            "pending_intent": "",
            "order_id": resolved_order_id,
            "refund_amount": refund_amount,
            "refund_decision": "reject",
        }

    if refund_amount >= 300:
        return {
            "log": ["refund_policy_check: 大额退款 -> need_human"],
            "pending_intent": "",
            "order_id": resolved_order_id,
            "refund_amount": refund_amount,
            "refund_decision": "need_human",
        }


    return {
        "log": ["refund_policy_check: 小额退款 -> approve"],
        "pending_intent": "",
        "order_id": resolved_order_id,
        "refund_amount": refund_amount,
        "refund_decision": "approve",
    }


def human_review(state: CustomerServiceState) -> dict:
    approved = interrupt(
        {
            "action": "需要人工审批大额退款",
            "order_id": state["order_id"],
            "refund_amount": state["refund_amount"],
            "hint": "输入 y 通过，输入 n 驳回",
        }
    )

    if approved:
        return {"log": ["human_review: 人工通过"], "refund_decision": "approve"}
    return {"log": ["human_review: 人工驳回"], "refund_decision": "reject"}


def refund_result(state: CustomerServiceState) -> dict:
    if state.get("response"):
        return {
            "log": ["refund_result: 使用上游话术"],
            "pending_intent": state.get("pending_intent", ""),
            "response": state["response"],
        }

    if state["refund_decision"] == "approve":
        return {
            "log": ["refund_result: approve"],
            "pending_intent": "",
            "response": (
                f"订单 {state['order_id']} 退款申请已通过，金额 ¥{state['refund_amount']:.2f}，"
                "预计 1-3 个工作日原路返回。"
            ),
        }
    return {
        "log": ["refund_result: reject"],
        "pending_intent": "",
        "response": "抱歉，当前订单不满足退款条件（签收超过 7 天或信息不完整）。",
    }
