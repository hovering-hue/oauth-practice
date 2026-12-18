import secrets, time
from flask import Flask, request, jsonify

app = Flask(__name__)

CLIENTS = {"my-client-id": "my-client-secret"}  # registered apps
TOKENS = {}                                      # token -> expiry time

@app.post("/token")
def token():
    if request.form.get("grant_type") != "client_credentials":
        return jsonify(error="unsupported_grant_type"), 400
    cid = request.form.get("client_id")
    secret = request.form.get("client_secret")
    scope = request.form.get("scope")
    if CLIENTS.get(cid) != secret:
        return jsonify(error="invalid_client"), 401
    tok = secrets.token_hex(16)
    TOKENS[tok] = { "expires": time.time() + 30, "scope": scope }  # expires in 30 seconds
    return jsonify(access_token=tok, token_type="Bearer", expires_in=30, scope=scope)

@app.get("/orders")
def orders():
    auth = request.headers.get("Authorization", "")
    tok = auth.removeprefix("Bearer ").strip()
    info = TOKENS.get(tok)

    if not info or info["expires"] < time.time():
        return jsonify(error="invalid_token"), 401
    if "orders.read" not in info["scope"].split():
        return jsonify(error="insufficient_scope"), 403

    return jsonify(orders=[{"id": 1, "item": "widget"}, {"id": 2, "item": "gadget"}])

if __name__ == "__main__":
    app.run(port=5000)