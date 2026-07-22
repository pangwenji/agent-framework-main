
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableWithMessageHistory
from langchain_community.chat_models.tongyi import ChatTongyi


_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(dotenv_path=_ROOT / ".env")


_llm = ChatTongyi(model="qwen-plus")


prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "你是简短应答的中文助手，记住对话里用户提到的专有名词。"),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}")
    ]
)


chain = prompt | _llm | StrOutputParser()

_store: dict[str, InMemoryChatMessageHistory] = {}


def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in _store:
        _store[session_id] = InMemoryChatMessageHistory()
    return _store[session_id]


with_message_history = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history",
)

if __name__ == "__main__":
    cfg = {"configurable": {"session_id": "demo-user-1"}}

    r1 = with_message_history.invoke({"input": "我最喜欢的编程语言是 Rust，请记住这一点。"}, config=cfg)


    print("轮1:", r1)

    r2 = with_message_history.invoke({"input": "我刚才说我最喜欢哪门语言？只回答语言名。"}, config=cfg)

    print("轮2:", r2)
