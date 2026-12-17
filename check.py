"""回归检查：python check.py，逐条核对视频里出现的结果。"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPORT = ["杭州  720 元", "上海  640 元", "成都  260 元"]
CASES = [
    (["run_cpython.py"], REPORT + ["里面没有敏感内容"]),
    (["run_monty.py"], REPORT + ["PermissionError: Permission denied: '/test-note.txt'"]),
    (["run_limits.py"], ["死循环：TimeoutError", "超大内存：MemoryError", "No module named 'numpy'", "NotImplementedError"]),
    (["run_typecheck.py"], ["ModuleNotFoundError", "MontyTypingError"]),
    (["run_leaky.py"], ["里面没有敏感内容"]),
    (["refund_start.py"], ["等待审批： refund ('A106', 320)", "pending.bin"]),
    (["refund_decide.py", "reject"], ["PermissionError: 审批人拒绝了这笔退款"]),
    (["refund_decide.py", "approve"], ["已退款 A106，320 元", "处理完毕，共 1 笔"]),
]
failed = 0
for args, wants in CASES:
    r = subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, text=True)
    out = r.stdout + r.stderr
    missing = [w for w in wants if w not in out]
    ok = r.returncode == 0 and not missing
    failed += not ok
    print("PASS" if ok else "FAIL", " ".join(args), missing or "")
# 沙箱里不能出现测试文件内容
out = subprocess.run([sys.executable, "run_monty.py"], cwd=HERE, capture_output=True, text=True).stdout
assert "没有敏感内容" not in out
sys.exit(bool(failed))
