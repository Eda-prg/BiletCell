import urllib.request
import json

# 1. Login
login_data = json.dumps({"identifier": "05321000004", "otp": "1234"}).encode('utf-8')
req = urllib.request.Request(
    'http://127.0.0.1:8000/api/v1/auth/login',
    data=login_data,
    headers={'Content-Type': 'application/json'},
    method='POST'
)
try:
    with urllib.request.urlopen(req) as response:
        res_data = json.loads(response.read().decode('utf-8'))
        print(res_data)
        token = res_data['access_token']  # Try getting access_token directly
        print("Logged in successfully.")
except Exception as e:
    print(f"Login Error: {e}")
    if hasattr(e, 'read'): print(e.read().decode())
    exit(1)

# 2. Lock Seats
lock_data = json.dumps({"event_id": 4, "seat_ids": [13]}).encode('utf-8')
req2 = urllib.request.Request(
    'http://127.0.0.1:8000/api/v1/seats/lock',
    data=lock_data,
    headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {token}'
    },
    method='POST'
)

try:
    with urllib.request.urlopen(req2) as response:
        print(response.status)
        print(response.read().decode('utf-8'))
except Exception as e:
    print(f"Lock Error: {e}")
    if hasattr(e, 'read'):
        print(e.read().decode('utf-8'))
