"""本机启动耗时：Monty 取一个新会话执行 1 + 1，对比新开一个 CPython 进程。"""
import statistics
import subprocess
import sys
import time
from pydantic_monty import Monty


def ms(fn, n=20, idle=0.0):
    out = []
    for _ in range(n):
        time.sleep(idle)
        t = time.perf_counter()
        fn()
        out.append((time.perf_counter() - t) * 1000)
    return statistics.median(out)


def open_pool():
    with Monty() as pool:
        with pool.checkout() as s:
            s.feed_run("1 + 1")


with Monty() as pool:
    def monty():
        with pool.checkout() as s:
            assert s.feed_run("1 + 1") == 2
    monty()
    print(f"Monty 新会话（池已就绪，连续）  {ms(monty):.2f} ms")
    print(f"Monty 新会话（池已就绪，空闲1秒）{ms(monty, idle=1):.2f} ms")
print(f"Monty 新建池 + 会话            {ms(open_pool):.1f} ms")
print(f"新开 CPython 进程              {ms(lambda: subprocess.run([sys.executable, '-c', 'print(1 + 1)'], capture_output=True, check=True)):.1f} ms")
