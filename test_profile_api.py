import requests
import json

BASE_URL = "http://localhost:8000/api"
USER_ID = 3

def test_get_user():
    print(f"Testing GET /usuarios/{USER_ID}/...")
    try:
        response = requests.get(f"{BASE_URL}/usuarios/{USER_ID}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

def test_patch_user():
    print(f"\nTesting PATCH /usuarios/{USER_ID}/...")
    data = {"nombre": "Test User Updated"}
    try:
        response = requests.patch(f"{BASE_URL}/usuarios/{USER_ID}/", json=data)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_get_user()
    test_patch_user()
