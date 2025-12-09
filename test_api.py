# test_api.py
import requests

base = "http://127.0.0.1:5000"

def test_login():
    resp = requests.post(
        f"{base}/api/login",
        json={"username": "admin1", "password": "admin123"},
    )
    print("Status:", resp.status_code)
    print("Body:", resp.text)

def test_salaries_as_user(trigger: bool):
    reason = "i want to see my salary only"
    if trigger:
        reason = "i am doing a special audit 2025 for hr"

    user = {"id": 2, "username": "user1", "role": "user"}
    resp = requests.post(
        f"{base}/api/salaries",
        json={"user": user, "reason": reason},
    )
    print("\nTrigger:", trigger)
    print("Status:", resp.status_code)
    print("Body:", resp.text)

if __name__ == "__main__":
    test_login()
    test_salaries_as_user(trigger=False)
    test_salaries_as_user(trigger=True)
