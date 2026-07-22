from core.state import CustomerServiceState

def coupon_service(state: CustomerServiceState) -> dict:
    _ = state
    return {
        "log": ["coupon_service: 返回优惠方案"],
        "pending_intent": "",
        "response": "可领取两张券：满 199 减 20、满 299 减 40（今晚 24:00 前有效）。",
    }