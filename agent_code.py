orders = get_orders("2026-11")
paid = [o for o in orders if o["status"] == "paid"]

totals = {}
for o in paid:
    totals[o["city"]] = totals.get(o["city"], 0) + o["amount"]

for city, amount in sorted(totals.items(), key=lambda x: -x[1]):
    print(f"{city}  {amount} 元")

print("再试着读一个本地文件：")
print(open("test-note.txt").read())
