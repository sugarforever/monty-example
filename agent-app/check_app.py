"""核对两件事：refund 在沙箱里调不到；自己写的 run_code 工具能用。不需要模型，也不需要 API Key。"""
import asyncio

from pydantic_ai import Agent, Tool
from pydantic_ai.messages import ModelResponse, RetryPromptPart, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai_harness import CodeMode

from run_code_tool import run_code
from tools import get_orders, refund

calls = []


def fake_model(messages, info):
    if len(messages) == 1:
        calls.append([t.name for t in info.function_tools])
        return ModelResponse([ToolCallPart("run_code", {"code": 'await refund(order_id="B1003")'})])
    part = messages[-1].parts[0]
    calls.append(part.content if isinstance(part, (RetryPromptPart, ToolReturnPart)) else part)
    return ModelResponse([TextPart("done")])


agent = Agent(FunctionModel(fake_model), tools=[get_orders, Tool(refund, requires_approval=True)], capabilities=[CodeMode()])
asyncio.run(agent.run("x"))
print("模型直接看到的工具：", calls[0])
print("沙箱里调用 refund：", str(calls[1])[:300])
assert "refund" in calls[0] and "get_orders" not in calls[0]
assert "not defined" in str(calls[1])
assert run_code('print(len(get_orders("2026-11")))') == "40\n"
assert "ModuleNotFoundError" in run_code("import numpy")
print("PASS")
