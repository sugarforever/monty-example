"""同一个问题，接入前后各跑 N 次，统计模型请求次数、token 和答案是否正确。"""
import asyncio
import statistics
import sys

from pydantic_ai import Agent
from pydantic_ai_harness import CodeMode

import tools
import tools_before

Q = "6 月到 11 月，已付款订单总金额最高的是哪个城市？一共多少元？"
BASE = "你是订单助手，用中文一句话回答。"
TIP = "写代码时只返回汇总结果，不要返回原始订单。"
CASES = {
    "接入前，直接调用工具": (tools_before.get_orders, BASE, []),
    "CodeMode，返回值没有类型": (tools_before.get_orders, BASE, [CodeMode()]),
    "CodeMode，返回值有类型": (tools.get_orders, BASE, [CodeMode()]),
    "CodeMode，有类型，加一句提示": (tools.get_orders, BASE + TIP, [CodeMode()]),
}


def correct(text):
    return "上海" in text and "26800" in text.replace(",", "").replace("，", "")


async def main(n):
    for name, (tool, instructions, caps) in CASES.items():
        agent = Agent("deepseek:deepseek-flash", instructions=instructions, tools=[tool], capabilities=caps)
        runs = []
        for _ in range(n):
            r = await agent.run(Q)
            runs.append((r.usage.requests, r.usage.input_tokens, r.usage.output_tokens, correct(r.output)))
        req, inp, out, ok = zip(*runs)
        print(f"{name}\n  答对 {sum(ok)}/{n}  请求中位数 {statistics.median(req):g}  输入中位数 {statistics.median(inp):,.0f}（{min(inp):,} 到 {max(inp):,}）  输出中位数 {statistics.median(out):,.0f}", flush=True)
        print("  明细", runs, flush=True)


asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 5))
