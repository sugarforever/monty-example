"""订单助手的两个工具。数据和退款都是模拟的。"""
import json
from pathlib import Path
from typing import Literal, TypedDict

DATA = Path(__file__).parent / "orders.json"


class Order(TypedDict):
    id: str
    month: str
    city: str
    amount: int
    status: Literal["paid", "cancelled"]


def get_orders(month: str) -> list[Order]:
    """查询某个月的全部订单。month 的格式是 2026-11。"""
    orders = json.loads(DATA.read_text(encoding="utf-8"))
    return [o for o in orders if o["month"] == month]


def refund(order_id: str) -> str:
    """给一笔订单退款。"""
    return f"已退款 {order_id}（模拟）"
