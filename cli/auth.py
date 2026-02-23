"""
Cognito PKCE authentication for the CLI.

Opens the browser to the Cognito hosted UI, starts a temporary local HTTP
server to capture the OAuth2 callback, then exchanges the code for tokens.

Prerequisite: http://localhost:<callback_port>/callback must be registered as
an allowed CallbackURL on the Cognito app client.  See backend/template.yaml
(CLICallbackURL parameter) — redeploy after adding it.
"""

import base64
import hashlib
import http.server
import secrets
import threading
import time
import urllib.parse
import webbrowser

import requests

from config import clear_tokens, load_config, load_tokens, save_tokens

# ─── PKCE helpers ─────────────────────────────────────────────────────────────


def _code_verifier() -> str:
    return secrets.token_urlsafe(96)  # ~128 chars, URL-safe


def _code_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode()).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode()


# ─── Local callback server ────────────────────────────────────────────────────


class _CallbackHandler(http.server.BaseHTTPRequestHandler):
    """Captures a single OAuth2 redirect and stores query params."""

    result: dict | None = None

    def do_GET(self):
        qs = urllib.parse.urlparse(self.path).query
        _CallbackHandler.result = dict(urllib.parse.parse_qsl(qs))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(
            b'<html><body style="font-family:monospace;padding:2rem;background:#111;color:#ddd">'
            b"<h2>&#x2713; Signed in</h2><p>You can close this tab and return to the terminal.</p>"
            b"</body></html>"
        )

    def log_message(self, *_):
        pass  # suppress access log noise


# ─── Public API ───────────────────────────────────────────────────────────────


def login() -> dict:
    """
    Run the PKCE login flow:
      1. Open browser to Cognito hosted UI
      2. Wait for redirect back to local callback server
      3. Exchange code for tokens and persist them

    Returns the raw token response dict.
    Raises RuntimeError on any failure.
    """
    cfg = load_config()
    missing = [k for k in ("api_endpoint", "cognito_domain", "client_id") if not cfg.get(k)]
    if missing:
        raise RuntimeError(
            f"Missing config key(s): {', '.join(missing)}\n"
            "Run:  ft configure --api-endpoint URL --cognito-domain URL --client-id ID"
        )

    port = int(cfg.get("callback_port", 9876))
    redirect_uri = f"http://localhost:{port}/callback"

    verifier = _code_verifier()
    challenge = _code_challenge(verifier)
    state = secrets.token_urlsafe(16)

    auth_qs = urllib.parse.urlencode(
        {
            "response_type": "code",
            "client_id": cfg["client_id"],
            "redirect_uri": redirect_uri,
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "scope": "openid email profile",
        }
    )
    auth_url = f"{cfg['cognito_domain'].rstrip('/')}/oauth2/authorize?{auth_qs}"

    # Start local server before opening the browser
    _CallbackHandler.result = None
    server = http.server.HTTPServer(("127.0.0.1", port), _CallbackHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    print(f"Opening browser…  (waiting on http://localhost:{port}/callback)")
    webbrowser.open(auth_url)

    deadline = time.monotonic() + 120
    while _CallbackHandler.result is None:
        if time.monotonic() > deadline:
            server.shutdown()
            raise RuntimeError("Login timed out after 120 s — no browser callback received.")
        time.sleep(0.1)

    server.shutdown()
    params = _CallbackHandler.result

    if "error" in params:
        raise RuntimeError(f"Auth error: {params.get('error_description', params['error'])}")
    if params.get("state") != state:
        raise RuntimeError("State mismatch in OAuth2 callback — possible CSRF.")

    # Exchange code for tokens
    resp = requests.post(
        f"{cfg['cognito_domain'].rstrip('/')}/oauth2/token",
        data={
            "grant_type": "authorization_code",
            "client_id": cfg["client_id"],
            "code": params["code"],
            "redirect_uri": redirect_uri,
            "code_verifier": verifier,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    resp.raise_for_status()
    tokens = resp.json()
    save_tokens(tokens)
    return tokens


def logout() -> None:
    clear_tokens()


def get_access_token() -> str | None:
    return load_tokens().get("access_token")
