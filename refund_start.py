"""第一步：运行到 refund() 就停下，把现场存成文件，然后退出。"""
from pathlib import Path
from pydantic_monty import FunctionSnapshot, Monty
from tools import get_orders

code = Path("agent_refund.py").read_text()

with Monty(request_timeout=5) as pool:
    with pool.checkout(limits={"max_feed_duration_secs": 1.0}) as session:
        step = session.feed_start(code, external_lookup={"get_orders": get_orders})

        while isinstance(step, FunctionSnapshot):
            if step.function_name == "refund":
                blob = step.dump()
                Path("pending.bin").write_bytes(blob)
                print("等待审批：", step.function_name, step.args)
                print(f"现场已保存：pending.bin，{len(blob)} 字节")
                break
            step = step.resume_auto()
