from database import orders

all_orders = list(orders.find({}))
print(f"Total orders: {len(all_orders)}")
for o in all_orders:
    print(f"Order: {o.get('order_number')}, Status: {o.get('status')}")
    for item in o.get('items', []):
        print(f"  - Product: {item.get('product_name')}, ID: {item.get('product_id')}, Price: {item.get('price')}")
