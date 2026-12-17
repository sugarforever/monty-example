from pydantic_ai import Agent, Tool
from pydantic_ai.capabilities import HandleDeferredToolCalls
from pydantic_ai_harness import CodeMode

from console import ask_human, chat
from tools import get_orders, refund

agent = Agent(
    "deepseek:deepseek-flash",
    instructions="你是订单助手，用中文一句话回答。",
    tools=[get_orders, Tool(refund, requires_approval=True)],
    capabilities=[CodeMode(), HandleDeferredToolCalls(ask_human)],
)

if __name__ == "__main__":
    chat(agent)
