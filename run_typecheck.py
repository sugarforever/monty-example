"""先做类型检查：不支持的写法在运行之前就会被拦下。"""
from pydantic_monty import Monty, MontyError

code = 'print("第一行")\nimport numpy\nprint(numpy.mean([1, 2]))'

with Monty(request_timeout=10) as pool:
    for check in (False, True):
        with pool.checkout(type_check=check) as session:
            print(f"--- type_check={check}", flush=True)
            try:
                session.feed_run(code)
            except MontyError as e:
                print(type(e).__name__, "|", str(e).strip().splitlines()[0])
