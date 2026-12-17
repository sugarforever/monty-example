"""生成六个月的模拟订单。种子固定，每次生成的内容都一样。"""
import json
import random

random.seed(16)
orders, n = [], 1000
for month in range(6, 12):
    for _ in range(40):
        n += 1
        orders.append({
            "id": f"B{n}",
            "month": f"2026-{month:02d}",
            "city": random.choice(["上海", "杭州", "成都", "北京"]),
            "amount": random.randrange(60, 900, 10),
            "status": random.choices(["paid", "cancelled"], [8, 2])[0],
        })
with open("orders.json", "w", encoding="utf-8") as f:
    json.dump(orders, f, ensure_ascii=False, indent=1)
print(len(orders), "条")
