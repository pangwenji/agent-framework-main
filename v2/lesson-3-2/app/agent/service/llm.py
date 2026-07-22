
import os


from langchain_community.chat_models.tongyi import ChatTongyi


def get_api_key() -> str:
    return (os.getenv("DASHSCOPE_API_KEY") or "").strip()


def build_llm() -> ChatTongyi:
    key = get_api_key()
    if not key:
        raise RuntimeError("未配置 DASHSCOPE_API_KEY")

    return ChatTongyi(
        model=os.getenv("DASHSCOPE_LLM_MODEL", "qwen-plus"),
        temperature=0,
        api_key=key,
    )
