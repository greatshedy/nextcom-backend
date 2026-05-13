import requests

base_url = "http://localhost:8000"
user_id = "2a580acc-a1d3-4b7f-980a-cca1d31b7f0c"

res = requests.get(f"{base_url}/orders/user/id/{user_id}")

print(f"Status: {res.status_code}")
print(f"Response: {res.text}")
