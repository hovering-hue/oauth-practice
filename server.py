import secrets, time
from flask import Flask, request, jsonify

app = Flask(__name__)

CLIENTS = {
    "my-client-id": {"secret": "my-client-secret", "scopes": ["orders.read"]},
    "admin-client": {"secret": "admin-secret", "scopes": ["orders.read", "orders.write"]},
}
TOKENS = {}                                      # token -> expiry time

def check_token(required_scope):
    """Returns (None, None) if OK, otherwise (error_response, status_code)."""
    auth = request.headers.get("Authorization", "")
    tok = auth.removeprefix("Bearer ").strip()
    info = TOKENS.get(tok)
    if not info or info["expires"] < time.time():
        return jsonify(error="invalid_token"), 401
    if required_scope not in info["scope"].split():
        return jsonify(error="insufficient_scope"), 403
    return None, None

@app.post("/token")
def token():
    if request.form.get("grant_type") != "client_credentials":
        return jsonify(error="unsupported_grant_type"), 400

    cid = request.form.get("client_id")
    secret = request.form.get("client_secret")
    client = CLIENTS.get(cid)
    if not client or client["secret"] != secret:
        return jsonify(error="invalid_client"), 401

    requested = request.form.get("scope", "").split()
    if not requested:
        requested = client["scopes"]              # no scope asked: give all allowed
    if not set(requested) <= set(client["scopes"]):
        return jsonify(error="invalid_scope"), 400

    scope = " ".join(requested)
    tok = secrets.token_hex(16)
    TOKENS[tok] = {"expires": time.time() + 30, "scope": scope}
    return jsonify(access_token=tok, token_type="Bearer",
                   expires_in=30, scope=scope)

ORDERS = [{"id": 1, "item": "widget"}, {"id": 2, "item": "gadget"}]

@app.get("/orders")
def list_orders():
    err, status = check_token("orders.read")
    if err:
        return err, status
    return jsonify(orders=ORDERS)

@app.post("/orders")
def create_order():
    err, status = check_token("orders.write")
    if err:
        return err, status
    data = request.get_json(silent=True) or {}
    if "item" not in data:
        return jsonify(error="item is required"), 400
    order = {"id": len(ORDERS) + 1, "item": data["item"]}
    ORDERS.append(order)
    return jsonify(order), 201

if __name__ == "__main__":
    app.run(port=5000)