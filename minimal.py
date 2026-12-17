import asyncio
from pydantic_monty import AsyncMonty

# 1. 宿主里真正的工具
async def get_weather(city):
    return {"北京": 3, "上海": 11}[city]

TOOLS = {"get_weather": get_weather}

# 2. 沙箱唯一的出口
async def call_tool(name, arguments):
    if name not in TOOLS:
        return f"Error: 没有工具 {name}"
    return await TOOLS[name](**arguments)

# 3. 这段是模型写的
code = """
temps = {}
for city in ["北京", "上海"]:
    temps[city] = await call_tool("get_weather", {"city": city})
print(max(temps, key=lambda c: temps[c]))
"""

async def main():
    async with AsyncMonty() as pool:
        async with pool.checkout(limits={"max_feed_duration_secs": 5}) as session:
            await session.feed_run(code, external_lookup={"call_tool": call_tool})

asyncio.run(main())
