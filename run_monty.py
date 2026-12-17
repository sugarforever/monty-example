from pathlib import Path
from pydantic_monty import Monty, MontyRuntimeError
from tools import get_orders

code = Path("agent_code.py").read_text()
limits = {"max_memory": 20_000_000, "max_feed_duration_secs": 1.0}

with Monty(request_timeout=5) as pool:
    with pool.checkout(limits=limits) as session:
        try:
            session.feed_run(code, external_lookup={"get_orders": get_orders})
        except MontyRuntimeError as e:
            print("Monty 拒绝：", e.display(format="type-msg"))
