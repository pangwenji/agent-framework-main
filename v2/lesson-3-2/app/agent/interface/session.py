
from pathlib import Path

from dotenv import load_dotenv


def load_local_env() -> None:
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")


def thread_config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}



def interrupt_payload(result: dict):
    data = result.get("__interrupt__")
    if not data:
        return None
    if isinstance(data, (list, tuple)) and data:
        first = data[0]
        return getattr(first, "value", first)
    return data
