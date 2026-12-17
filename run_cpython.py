from pathlib import Path
from tools import get_orders

code = Path("agent_code.py").read_text()

exec(code, {"get_orders": get_orders})
