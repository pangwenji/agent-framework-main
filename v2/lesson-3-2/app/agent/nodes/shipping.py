from core.state import CustomerServiceState
from data.orders import ORDER_DB


def shipping_service(state: CustomerServiceState) -> dict:

    order_id = (state.get("order_id") or "").upper()
    phone = state.get("phone") or ""


    if not order_id and not phone:
        return {
            "log": ["shipping_service: 缺少查询凭证"],
            "pending_intent": "shipping",
            "response": "为了保护隐私，请提供订单号（如 A10001）或下单手机号，我来帮你查物流。",
        }

    order = ORDER_DB.get(order_id) if order_id else None

    resolved_order_id = order_id

    if order and phone and order.get("phone") != phone:
        return {
            "log": ["shipping_service: 订单号与手机号不匹配"],
            "pending_intent": "shipping",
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
            "log": ["shipping_service: 未找到订单"],
            "pending_intent": "shipping",
            "response": "未找到匹配订单，请核对订单号或手机号是否正确。",
        }


    response = (
        f"订单 {resolved_order_id} 当前状态：{order['status']}。"
        f" 运单号：{order['tracking_no'] or '暂无'}。"
    )

    return {"log": ["shipping_service: 返回物流信息"], "pending_intent": "", "response": response}
