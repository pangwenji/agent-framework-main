from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import  END, START, StateGraph
from core.state import CustomerServiceState
from nodes.intent import detect_intent
from nodes.general import general_service
from nodes.shipping import shipping_service
from nodes.coupon import coupon_service
from nodes.refund import refund_policy_check, refund_result, human_review
from core.routes import route_by_intent, route_refund


def build_graph():

    builder = StateGraph(CustomerServiceState)

    builder.add_node("intent_detector", detect_intent)
    builder.add_node("general_service", general_service)
    builder.add_node("shipping_service", shipping_service)
    builder.add_node("coupon_service", coupon_service)
    builder.add_node("refund_policy_check", refund_policy_check)
    builder.add_node("refund_result", refund_result)
    builder.add_node("human_review", human_review)



    builder.add_edge(START, "intent_detector")



    builder.add_conditional_edges(
        "intent_detector",
        route_by_intent,
        {
            "shipping": "shipping_service",
            "refund": "refund_policy_check",
            "coupon": "coupon_service",
            "general": "general_service",
        }
    )

    builder.add_conditional_edges(
        "refund_policy_check",
        route_refund,
        {
            "approve": "refund_result",
            "reject": "refund_result",
            "need_human": "human_review",

        }
    )
    builder.add_edge("human_review", "refund_result")

    builder.add_edge("shipping_service", END)
    builder.add_edge("refund_result", END)
    builder.add_edge("coupon_service", END)
    builder.add_edge("general_service", END)


    return builder.compile(checkpointer=InMemorySaver())

