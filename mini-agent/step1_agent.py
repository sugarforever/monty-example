"""第 1 步：极简 Agent，模型直接调用天气工具。"""
from pydantic_ai import Agent

from show_loop import show

agent = Agent(
    "deepseek:deepseek-flash",
    instructions="用中文一句话回答，温度的单位写“度”。天气只能通过工具查询。",
)


@agent.tool_plain
async def get_weather(city: str) -> int:
    """查询一个城市现在的气温，单位是摄氏度。"""
    return {"北京": 3, "上海": 11, "广州": 19, "哈尔滨": -15}[city]


question = "北京、上海、广州、哈尔滨，哪个最暖和？比最冷的高多少度？"
result = agent.run_sync(question, event_stream_handler=show)
print("[最终回答]", result.output)
