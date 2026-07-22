from core.state import CustomerServiceState


def general_service(state: CustomerServiceState) -> dict:
    _ = state


    return {
        "log": ["general_service: 通用答复"],
        "pending_intent": "",
        "response": "我是电商客服助手。你可以问我：物流、退款、优惠券。",
    }