"""第二步：换一个进程，读回现场，由人决定是否放行。"""
import sys
from pathlib import Path
from pydantic_monty import Monty, MontyRuntimeError
from tools import refund

with Monty(request_timeout=5) as pool:
    with pool.checkout() as session:
        step = session.load_snapshot(Path("pending.bin").read_bytes())
        print("待审批：", step.function_name, step.args, flush=True)

        if sys.argv[1] == "approve":
            answer = {"return_value": refund(*step.args)}
        else:
            answer = {"exception": PermissionError("审批人拒绝了这笔退款")}

        try:
            step.resume(answer)
        except MontyRuntimeError as e:
            print("代码收到：", e.display(format="type-msg"))
