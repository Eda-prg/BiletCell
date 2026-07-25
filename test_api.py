import urllib.request
import json

data = json.dumps({"event_id": 4, "seat_ids": [14]}).encode('utf-8') # assume event 4 has seat 14
req = urllib.request.Request(
    'http://127.0.0.1:8000/api/v1/seats/lock',
    data=data,
    headers={
        'Content-Type': 'application/json',
        # we don't have token but let's see if we get 401 Unauthorized or Connection Error
    },
    method='POST'
)

try:
    with urllib.request.urlopen(req) as response:
        print(response.status)
        print(response.read().decode('utf-8'))
except Exception as e:
    print(f"Error: {e}")
    if hasattr(e, 'read'):
        print(e.read().decode('utf-8'))
