import re

def extract_refund_amount(text: str, fallback: float) -> float:
    cleaned = re.sub(r"\b[aA]\d{5}\b", "", text)
    m = re.search(r"(?:￥|¥|rmb)?\s*(\d+(?:\.\d{1,2})?)", cleaned.lower())
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            pass
    return fallback


def extract_order_id(text: str) -> str:
    m = re.search(r"\b[Aa]\d{5}\b", text)
    return m.group(0).upper() if m else ""

def extract_phone_number(text: str) -> str:
    # 支持 13800138000 / +86 13800138000 / 138-0013-8000
    m = re.search(r"(?<!\d)(?:\+?86[-\s]?)?(1[3-9]\d{9})(?!\d)", text)
    return m.group(1) if m else ""
