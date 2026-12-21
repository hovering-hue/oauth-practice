# OAuth2 Client Credentials Practice

A small local project for learning the OAuth2 **Client Credentials** flow. It has a fake authorization server and API (Flask) and a Python client that gets a token, caches it, and calls the API.

Everything runs on your own computer. All credentials in this project are fake and for practice only.

## What it demonstrates

- Requesting an access token with a client ID and secret
- Sending the token as `Authorization: Bearer <token>`
- Token expiry (30 seconds) and caching in the client
- Retrying once when the API returns `401`
- Scopes: each client may only receive the scopes it is allowed
- Endpoint-level permission checks (`401` vs `403`)
- Keeping secrets out of the code with a `.env` file

## Files

| File | Purpose |
|---|---|
| `server.py` | Flask app with the token endpoint and the `/orders` API |
| `client.py` | Client that fetches and caches a token, then calls the API |
| `.env` | Your local credentials (not committed to Git) |
| `.gitignore` | Keeps `.env` and `__pycache__/` out of Git |

## Setup

```bash
pip install flask requests python-dotenv
```

Create a `.env` file in the project folder:

```
CLIENT_ID=my-client-id
CLIENT_SECRET=my-client-secret
```

No quotes and no spaces around `=`. The file must be named exactly `.env`.

## Run

Use two Git Bash windows, both inside the project folder.

**Window 1: start the server and leave it running**

```bash
python server.py
```

**Window 2: run the client**

```bash
python client.py
```

Expected behavior: "Fetched new token" prints once, the orders print twice (the second call reuses the cached token), then after a 35-second pause a new token is fetched because the old one expired.

## Registered clients

| Client ID | Secret | Allowed scopes |
|---|---|---|
| `my-client-id` | `my-client-secret` | `orders.read` |
| `admin-client` | `admin-secret` | `orders.read`, `orders.write` |

To run the client as the admin, change the values in `.env`.

## API

### `POST /token`

Form fields: `grant_type=client_credentials`, `client_id`, `client_secret`, and optionally `scope` (space-separated). If no scope is given, the client receives all scopes it is allowed.

| Response | Meaning |
|---|---|
| `200` with `access_token` | Success |
| `400 unsupported_grant_type` | Wrong grant type |
| `400 invalid_scope` | Requested a scope the client is not allowed |
| `401 invalid_client` | Wrong ID or secret |

### `GET /orders`

Requires scope `orders.read`. Returns the list of orders.

### `POST /orders`

Requires scope `orders.write`. JSON body: `{"item": "gizmo"}`. Returns the new order with `201`.

| Response | Meaning |
|---|---|
| `401 invalid_token` | Missing, unknown or expired token |
| `403 insufficient_scope` | Valid token without the required scope |
| `400` | Request body missing `item` |

## Try it with curl

Tokens expire after 30 seconds, so get a token and use it in the same command:

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:5000/token \
  -d grant_type=client_credentials -d client_id=my-client-id \
  -d client_secret=my-client-secret -d scope=orders.read \
  | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -i -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/orders
```

Expected results:

| Client and scope | Request | Result |
|---|---|---|
| `my-client-id`, `orders.read` | `GET /orders` | `200` |
| `my-client-id`, `orders.read` | `POST /orders` | `403` |
| `my-client-id`, `orders.write` | token request | `400 invalid_scope` |
| `admin-client`, `orders.write` | `POST /orders` | `201` |

## Troubleshooting

| Problem | Fix |
|---|---|
| `Connection refused` | The server isn't running. Start `python server.py` in another window |
| `invalid_client` | Check the ID and secret match the table above exactly |
| `invalid_token` | The token expired (30 seconds). Request a new one |
| "Set CLIENT_ID and CLIENT_SECRET..." | `.env` is missing, misnamed (e.g. `.env.txt`), or you're in the wrong folder |
| `name 'app' is not defined` | `app = Flask(__name__)` is missing or below the routes in `server.py` |

## Limitations

This is a learning project, not production code:

- Tokens and orders are stored in memory and reset when the server restarts
- Secrets are stored in plain text in `server.py`
- The server runs over plain HTTP; real APIs must use HTTPS

## Next steps

- Add a database for clients, tokens and orders
- Add token refresh and revocation
- Build a webhook receiver that verifies HMAC signatures
