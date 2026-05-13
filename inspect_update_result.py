from database import orders
from datetime import datetime, timezone

order_number = "ORD-323B2466"
update_data = {"status": "shipped", "updated_at": datetime.now(timezone.utc)}

try:
    result = orders.update_one(
        {"order_number": order_number},
        {"$set": update_data}
    )
    print(f"Result type: {type(result)}")
    print(f"Result dir: {dir(result)}")
    print(f"update_info: {result.update_info}")
    print(f"raw_results: {result.raw_results}")
except Exception as e:
    print(f"Error: {e}")
