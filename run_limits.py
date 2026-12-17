"""死循环、超大内存、缺少的库，分别会怎样。"""
from pydantic_monty import Monty, MontyError

cases = {
    "死循环": "while True:\n    pass",
    "超大内存": "'x' * 10**12",
    "导入 numpy": "import numpy",
    "使用 del": "x = 1\ndel x",
}
limits = {"max_memory": 20_000_000, "max_feed_duration_secs": 0.5}

with Monty(request_timeout=5) as pool:
    for name, code in cases.items():
        with pool.checkout(limits=limits) as session:
            try:
                session.feed_run(code)
                print(f"{name}：正常结束")
            except MontyError as e:
                print(f"{name}：{e.display(format='type-msg')}")
