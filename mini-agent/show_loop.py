"""把 agent loop 的每一步实时打印出来。"""


async def show(ctx, events):
    async for event in events:
        if event.event_kind == "function_tool_call":
            args = event.part.args_as_dict()
            print(f"[第 {ctx.run_step} 轮] 模型调用 {event.part.tool_name}", end=" ")
            print("\n" + args["code"].strip() if "code" in args else args)
        elif event.event_kind == "function_tool_result":
            print(f"[工具返回] {str(event.part.content).strip()}")
