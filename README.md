# Flask OAuth2 Demo

## Setup
1. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2. `poetry install`
3. `cp .env.example .env` and fill in:
   - `OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET`
   - `OAUTH_AUTHORIZE_URL`, `OAUTH_TOKEN_URL`
   - `OAUTH_USERINFO_URL`
4. `python app.py` and open http://127.0.0.1:5000

## Notes
- Uses Authorization Code flow.
- Stores tokens in Flask session for demo purposes only. For production, use server-side storage and HTTPS with Secure cookies.
- If your provider supports OIDC, set `OAUTH_USERINFO_URL` to auto-fetch user data after login.
