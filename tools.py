"""宿主这一侧的函数：只有这里能读到订单数据。"""
import json
from pathlib import Path

DATA = Path(__file__).parent / "data" / "orders.json"


def get_orders(month: str) -> list[dict]:
    orders = json.loads(DATA.read_text(encoding="utf-8"))
    return [o for o in orders if o["month"] == month]


def refund(order_id: str, amount: int) -> str:
    # 模拟退款，不连接任何支付系统
    return f"已退款 {order_id}，{amount} 元"
