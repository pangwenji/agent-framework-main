"""
知识点：Chain vs Agent — Chain 路径写死；Agent 用 create_agent 由模型决定是否调工具。

运行（在 lesson-3-1 目录）：
  uv run python examples/reference/01_chain_vs_agent.py
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool

_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_ROOT / ".env")

AGENT_SYSTEM_PROMPT = (
    "你是会务助手。若用户问某城市办活动档期，请调用 search_schedule；"
    "否则直接简短回答。不要编造未返回的档期细节。"
)
MAX_ROUNDS = 4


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


def print_agent_trajectory(messages: Sequence[BaseMessage]) -> None:
    """把 create_agent 返回的消息格式化为 Agent 轨迹（轮次 + 工具 / 直接回答）。"""
    round_i = 0
    i = 0
    while i < len(messages):
        msg = messages[i]
        if isinstance(msg, AIMessage):
            round_i += 1
            if getattr(msg, "tool_calls", None):
                for tc in msg.tool_calls:
                    print(f"  第 {round_i} 轮 → 调用工具 {tc['name']}({tc['args']})")
                i += 1
                while i < len(messages) and isinstance(messages[i], ToolMessage):
                    print("           Observation:", messages[i].content)
                    i += 1
                continue
            print(f"  第 {round_i} 轮 → 直接回答:", msg.content)
        i += 1


def demo_chain(llm: ChatTongyi) -> None:
    extract_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "从用户输入中提取 3 个关键词，用逗号分隔，不要解释。"),
            ("human", "{text}"),
        ]
    )
    summarize_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "根据关键词写一句不超过 30 字的中文摘要。"),
            ("human", "关键词：{keywords}"),
        ]
    )
    step1 = extract_prompt | llm | StrOutputParser()
    step2 = summarize_prompt | llm | StrOutputParser()

    user_text = "公司下季度要在杭州办一场面向开发者的 AI 技术沙龙，预算有限。"
    keywords = step1.invoke({"text": user_text})
    summary = step2.invoke({"keywords": keywords})

    print("【Chain】路径固定：提取关键词 → 写摘要")
    print("  用户输入:", user_text)
    print("  关键词:", keywords)
    print("  摘要:", summary)


@tool
def search_schedule(city: str) -> str:
    """查询某城市近期是否有适合办技术沙龙的活动档期说明（教学用假数据）。"""
    fake = {
        "杭州": "11 月有两个周末空闲场馆；12 月初展会较多。",
        "上海": "12 月档期紧张，建议提前两个月预订。",
    }
    return fake.get(city, f"{city}：暂无档期数据，请联系会务组。")


def demo_agent(llm: ChatTongyi, user_text: str, max_rounds: int = MAX_ROUNDS) -> None:
    agent = create_agent(
        model=llm,
        tools=[search_schedule],
        system_prompt=AGENT_SYSTEM_PROMPT,
    )
    print("【Agent · create_agent】模型决定是否调工具：")
    print("  用户输入:", user_text)
    result = agent.invoke(
        {"messages": [HumanMessage(content=user_text)]},
        config={"recursion_limit": max_rounds * 2 + 2},
    )
    print_agent_trajectory(result["messages"])


def main() -> None:
    llm = build_llm()
    print("=" * 60)
    demo_chain(llm)
    print()
    print("=" * 60)
    demo_agent(llm, "我们想在杭州办开发者沙龙，档期怎么样？")
    print()
    demo_agent(llm, "用一句话解释什么是 Chain。")


if __name__ == "__main__":
    main()
