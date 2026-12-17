orders = get_orders("2026-11")
duplicated = [o for o in orders if o["note"] == "重复扣款"]

for o in duplicated:
    result = refund(o["id"], o["amount"])
    print(result)

print(f"处理完毕，共 {len(duplicated)} 笔")
