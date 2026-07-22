

from interface.session import load_local_env,thread_config, interrupt_payload
from core.graph import build_graph
from core.state import make_init_state
from langgraph.types import Command



def run_chat() -> None:
    """

    :return:
    """
    # 加载环境变量
    load_local_env()

    app = build_graph()




    print("=" * 64)
    print("LangGraph 电商客服 Demo")
    print("可提问：")
    print("- 物流：我的 A10001 到哪了？")
    print("- 退款：A10001 我要退款 500（会触发人工审批）")
    print("- 优惠：有优惠券吗？")
    print("输入 quit 退出")
    print("=" * 64)


    turn = 0
    pending_intent = ""

    while True:
        user_input = input("\n用户: ").strip()
        if user_input.lower() in {"quit", "exit"}:
            break
        if not user_input:
            continue

        turn += 1
        config = thread_config(f"lesson-3-2{turn}")


        result = app.invoke(make_init_state(user_input, pending_intent), config)
        pending_intent = result.get("pending_intent", pending_intent)
        payload = interrupt_payload(result)

        if payload:
            print("\n[流程暂停] 命中人工审批节点")
            print("审批载荷:", payload)
            approve = input("运营同学是否通过？(y/n): ").strip().lower()
            resumed = app.invoke(Command(resume=approve in {"y", "yes"}), config)
            pending_intent = resumed.get("pending_intent", pending_intent)
            print(f"\n客服: {resumed['response']}")
            print("流程日志:", " -> ".join(resumed.get("log", [])))
            continue

        print(f"\n客服: {result['response']}")
        print("流程日志:", " -> ".join(result.get("log", [])))