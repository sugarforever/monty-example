"""命令行对话。跟 Monty 没有关系，接入前后都不用改。"""
from pydantic_ai.messages import FunctionToolCallEvent


def ask_human(ctx, requests):
    """需要审批的工具，停下来问人。"""
    answers = {}
    for call in requests.approvals:
        reply = input(f"[审批] {call.tool_name} {call.args_as_dict()}，批准吗？(y/n) ")
        answers[call.tool_call_id] = reply.strip().lower() == "y"
    return requests.build_results(approvals=answers)


async def show(ctx, events):
    """实时打印模型调用了什么工具。"""
    async for event in events:
        if isinstance(event, FunctionToolCallEvent):
            args = event.part.args_as_dict()
            if event.part.tool_name == "run_code":
                print("[run_code]")
                print("\n".join("  " + line for line in args["code"].strip().splitlines()), flush=True)
            else:
                print(f"[工具] {event.part.tool_name} {args}", flush=True)


def chat(agent):
    history = []
    while question := input("你：").strip():
        result = agent.run_sync(question, message_history=history, event_stream_handler=show)
        usage = result.usage
        print(f"助手：{result.output}")
        print(f"（输入 {usage.input_tokens:,} tokens，输出 {usage.output_tokens:,} tokens）")
        history = result.all_messages()
