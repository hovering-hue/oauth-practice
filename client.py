from dotenv import load_dotenv
load_dotenv()
import os, time, requests

BASE = "http://localhost:5000"
CLIENT_ID = os.environ.get("CLIENT_ID")
CLIENT_SECRET = os.environ.get("CLIENT_SECRET")

if not CLIENT_ID or not CLIENT_SECRET:
    raise SystemExit("Set CLIENT_ID and CLIENT_SECRET environment variables first.")

_token = None
_expires_at = 0

def get_token():
    global _token, _expires_at
    if _token and time.time() < _expires_at - 5:   # reuse cached token
        return _token
    r = requests.post(f"{BASE}/token", data={
        "grant_type": "client_credentials",
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "scope": "orders.read"
    })
    r.raise_for_status()
    body = r.json()
    _token = body["access_token"]
    _expires_at = time.time() + body["expires_in"]
    print("Fetched new token")
    return _token

def get_orders():
    r = requests.get(f"{BASE}/orders",
                     headers={"Authorization": f"Bearer {get_token()}"})
    if r.status_code == 401:            # token rejected: get a fresh one, retry once
        global _token
        _token = None
        r = requests.get(f"{BASE}/orders",
                         headers={"Authorization": f"Bearer {get_token()}"})
    r.raise_for_status()
    return r.json()

print(get_orders())
print(get_orders())      # should reuse the cached token
time.sleep(35)
print(get_orders())      # token expired, so it fetches a new one