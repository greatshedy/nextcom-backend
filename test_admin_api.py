import requests
import os
from dotenv import load_dotenv

load_dotenv()


base_url = "http://localhost:8000" # Assuming backend is on 8000

# First login to get token
login_res = requests.post(f"{base_url}/users/login", json={
    "email": os.getenv("ADMIN_EMAIL"),
    "password": os.getenv("ADMIN_PASSWORD")
})


if login_res.status_code == 200:
    token = login_res.json().get("token")
    print(f"Login successful. Token: {token[:10]}...")
    
    # Test endpoints
    endpoints = [
        "/admin/stats",
        "/orders/admin/all-orders?limit=5",
        "/admin/recent-activity",
        "/admin/products"
    ]
    
    headers = {"Authorization": f"Bearer {token}"}
    for ep in endpoints:
        res = requests.get(f"{base_url}{ep}", headers=headers)
        print(f"Endpoint {ep}: Status {res.status_code}")
        if ep == "/orders/admin/all-orders?limit=5" and res.status_code == 200:
            import json
            print(f"Orders Data: {json.dumps(res.json(), indent=2)}")
        if res.status_code != 200:
            print(f"Error in {ep}: {res.text}")
else:
    print(f"Login failed: {login_res.status_code}")
    print(login_res.text)
