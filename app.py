"""Flask OAuth2 Demo Client using Authlib."""

import os

from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask import (
    Flask,
    Response,
    redirect,
    render_template_string,
    session,
    url_for,
)


load_dotenv()

# --- Flask app setup ---
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")
app.config["SESSION_COOKIE_SAMESITE"] = (
    "Lax"  # consider "None" + secure cookies behind HTTPS in prod
)
app.config["SESSION_COOKIE_SECURE"] = False  # set True in production (HTTPS)

# --- OAuth client setup (Authlib) ---
oauth = OAuth(app)

AUTHORIZE_URL = os.getenv("OAUTH_AUTHORIZE_URL")
TOKEN_URL = os.getenv("OAUTH_TOKEN_URL")
USERINFO_URL = os.getenv("OAUTH_USERINFO_URL")  # optional (OIDC-style)
SCOPES = os.getenv("OAUTH_SCOPES", "openid profile email")
OAUTH_DISCOVERY_URL = os.getenv("OAUTH_DISCOVERY_URL")
oauth.register(
    name="provider",
    client_id=os.getenv("OAUTH_CLIENT_ID"),
    client_secret=os.getenv("OAUTH_CLIENT_SECRET"),
    server_metadata_url=os.getenv("OAUTH_DISCOVERY_URL"),
    authorize_url=AUTHORIZE_URL,
    access_token_url=TOKEN_URL,
    client_kwargs={"scope": SCOPES},
)

# --- Tiny template ---
PAGE = """
<!doctype html>
<title>Flask OAuth2 Demo</title>
<h1>Flask OAuth2 Demo</h1>
{% if user %}
  <p><strong>Signed in.</strong></p>
  <pre>{{ user|tojson(indent=2) }}</pre>
  <p><a href="{{ url_for('logout') }}">Logout</a></p>
{% else %}
  <p>You are not signed in.</p>
  <a href="{{ url_for('login') }}">Login with OAuth2</a>
{% endif %}
"""


@app.route("/")
def index() -> str:
    """Home page."""
    user = session.get("user")
    return render_template_string(PAGE, user=user)


@app.route("/login")
def login() -> Response:
    """Redirect to OAuth2 provider for login."""
    redirect_uri = url_for("auth_callback", _external=True)
    return oauth.provider.authorize_redirect(redirect_uri)


@app.route("/callback")
def auth_callback() -> Response:
    """OAuth2 provider callback endpoint."""
    token = oauth.provider.authorize_access_token()

    # Keep tokens in session (encrypt/sign via Flask secret key).
    # For prod, prefer server-side storage.
    session["token"] = token

    # Optionally fetch user profile (if your server has a userinfo endpoint)
    user = None
    if USERINFO_URL:
        try:
            resp = oauth.provider.get(USERINFO_URL, token=token)
            resp.raise_for_status()
            user = resp.json()
        except Exception:
            # If userinfo not available or fails, store minimal token info
            user = {"token_received": True}
    else:
        user = {"token_received": True}

    session["user"] = user
    return redirect(url_for("index"))


@app.route("/logout")
def logout() -> Response:
    """Logout endpoint."""
    # Clear local session
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    # For local dev only. Use a proper WSGI server (gunicorn/uvicorn)
    # in production behind HTTPS.
    port = int(os.getenv("FLASK_RUN_PORT", "5000"))
    app.run(
        host="127.0.0.1",
        port=port,
        debug=bool(int(os.getenv("FLASK_DEBUG", "1"))),
    )
