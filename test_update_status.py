import requests

base_url = "http://localhost:8000"
order_number = "ORD-323B2466"

res = requests.patch(f"{base_url}/orders/{order_number}/update-status", json={
    "status": "shipped"
})

print(f"Status: {res.status_code}")
print(f"Response: {res.text}")
