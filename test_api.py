import requests
import json


BASE_URL = "http://127.0.0.1:8000/api"

reg_data = {
    "email": "test@example.com",
    "password": "test123",
    "confirm_password": "test123",
    "first_name": "Test",
    "last_name": "User",
}
r = requests.post(f"{BASE_URL}/register/", json=reg_data)
print("Register:", r.status_code, r.json())

login_data = {"email": "test@example.com", "password": "test123"}
session = requests.Session()
r = session.post(f"{BASE_URL}/login/", json=login_data)
print("Login:", r.status_code, r.json())

item_data = {"name": "Test Item"}
r = session.post(f"{BASE_URL}/mock-items/", json=item_data)
print("Create item:", r.status_code, r.json())
item_id = r.json().get("id")

r = session.get(f"{BASE_URL}/mock-items/")
print("List items:", r.status_code, r.json())

if item_id:
    r = session.get(f"{BASE_URL}/mock-items/{item_id}/")
    print("Item detail:", r.status_code, r.json())

r = session.get(f"{BASE_URL}/profile/")
print("Profile:", r.status_code, r.json())

r = session.post(f"{BASE_URL}/logout/")
print("Logout:", r.status_code, r.json())
