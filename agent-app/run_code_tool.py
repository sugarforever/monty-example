"""不用 Pydantic AI 时，自己给 Agent 加一个 run_code 工具。"""
from pydantic_monty import Monty, MontyError

from tools import get_orders

LIMITS = {"max_memory": 50_000_000, "max_feed_duration_secs": 5.0}


def run_code(code: str) -> str:
    """执行一小段 Python，可以调用 get_orders(month)，用 print 输出结果。"""
    printed = []
    with Monty() as pool, pool.checkout(limits=LIMITS) as session:
        try:
            session.feed_run(
                code,
                external_lookup={"get_orders": get_orders},
                print_callback=lambda stream, text: printed.append(text),
            )
        except MontyError as e:
            return f"代码出错，请修改后重试：{e}"
    return "".join(printed)
