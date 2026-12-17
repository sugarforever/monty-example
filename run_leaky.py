"""反例：宿主函数给得太宽，Monty 也拦不住。"""
from pathlib import Path
from pydantic_monty import Monty


def read_file(path: str) -> str:
    return Path(path).read_text()  # 没有检查 path


with Monty(request_timeout=5) as pool:
    with pool.checkout() as session:
        session.feed_run(
            'print(read_file("test-note.txt"))',
            external_lookup={"read_file": read_file},
        )
