"""第 2 步：加入 Monty，模型改为写一段代码，在代码里调用天气工具。"""
from pydantic_ai import Agent
from pydantic_monty import AsyncMonty, MontyError

from show_loop import show

agent = Agent(
    "deepseek:deepseek-flash",
    instructions="用中文一句话回答，温度的单位写“度”。天气只能通过工具查询。",
)


async def get_weather(city: str) -> int:
    """查询一个城市现在的气温，单位是摄氏度。"""
    return {"北京": 3, "上海": 11, "广州": 19, "哈尔滨": -15}[city]


@agent.tool_plain
async def run_code(code: str) -> str:
    """运行一段 Python，返回 print 的内容。一次写完所有查询和计算。

    只支持 Python 的一个子集，没有第三方库，不能读文件和联网。
    代码里可以直接调用：await get_weather(city: str) -> int，返回摄氏度。
    """
    printed = []
    try:
        async with AsyncMonty() as pool:
            async with pool.checkout(limits={"max_feed_duration_secs": 5}) as session:
                await session.feed_run(
                    code,
                    external_lookup={"get_weather": get_weather},
                    print_callback=lambda stream, text: printed.append(text),
                )
    except MontyError as e:
        return f"代码出错，请修改后重试：{e}"
    return "".join(printed)


question = "北京、上海、广州、哈尔滨，哪个最暖和？比最冷的高多少度？"
result = agent.run_sync(question, event_stream_handler=show)
print("[最终回答]", result.output)
