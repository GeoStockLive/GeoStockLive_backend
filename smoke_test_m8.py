import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_root():
    response = requests.get(f"{BASE_URL}/")
    print(f"GET /: {response.json()}")

def test_auth():
    payload = {"username": "admin", "password": "password"}
    response = requests.post(f"{BASE_URL}/auth/login", json=payload)
    print(f"POST /auth/login: {response.status_code}")
    return response.json().get("access_token")

def test_data_endpoints(token):
    headers = {"Authorization": f"Bearer {token}"}
    for endpoint in ["signals", "events", "risk"]:
        start_time = time.time()
        response = requests.get(f"{BASE_URL}/{endpoint}/", headers=headers)
        end_time = time.time()
        print(f"GET /{endpoint}: {response.status_code} (Time: {int((end_time-start_time)*1000)}ms)")

if __name__ == "__main__":
    print("Starting API Gateway Smoke Test...")
    try:
        test_root()
        token = test_auth()
        test_data_endpoints(token)
        print("API Gateway Smoke Test Completed.")
    except Exception as e:
        print(f"Test failed: {e}. Ensure API Gateway is running on localhost:8000.")
