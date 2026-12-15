"""Log in with Discord: the standard OAuth2 authorization-code flow with PKCE.

kosaksi.co is a desktop app, so it can't keep a client secret. Discord supports this case: with
"Public Client" turned on for the application, the code is exchanged using a one-time PKCE verifier
instead of a secret. Flow:
  1. begin()  -> a discord.com/oauth2/authorize URL; the user's browser opens it and they click Authorize
  2. Discord redirects to http://127.0.0.1:7878/auth/callback?code=...&state=...
  3. finish() -> exchanges the code for tokens, then reads the user's profile
"""
import base64
import hashlib
import json
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://discord.com/api/v10"
AUTHORIZE_URL = "https://discord.com/oauth2/authorize"
SCOPES = "identify"
UA = {"User-Agent": "kosaksi.co/1.0 (+https://github.com/shanealvin1904/kosaksi.co)"}
PENDING_TTL = 600          # a login started more than 10 minutes ago is stale


class AuthError(Exception):
    pass


def _b64url(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


def _request(method, url, form=None, token=None, timeout=15):
    headers = dict(UA)
    data = None
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read() or b"{}")
        except ValueError:
            body = {}
        raise AuthError(_friendly(e.code, body)) from None
    except (urllib.error.URLError, OSError) as e:
        raise AuthError("Couldn't reach Discord. Check your internet connection. (%s)" % getattr(e, "reason", e)) from None


def _friendly(status, body):
    err = body.get("error") if isinstance(body, dict) else None
    desc = (body.get("error_description") or body.get("message") or "") if isinstance(body, dict) else ""
    if err == "invalid_client":
        return "Discord login isn't switched on for kosaksi.co yet (the app needs 'Public Client' enabled)."
    if err == "invalid_grant":
        return "That login link expired or was already used. Please log in again."
    if err == "invalid_request" and "redirect" in desc.lower():
        return "Discord doesn't recognise kosaksi.co's login address yet (the redirect URL isn't registered)."
    if status == 429:
        return "Discord is rate-limiting logins right now. Wait a minute and try again."
    return "Discord refused the login (%s%s)." % (err or status, (": " + desc) if desc else "")


class DiscordAuth:
    def __init__(self, client_id, redirect_uri):
        self.client_id = str(client_id)
        self.redirect_uri = redirect_uri
        self.pending = {}           # state -> (code_verifier, started_at)

    def begin(self):
        """Start a login. Returns the Discord page to open in the browser."""
        now = time.time()
        self.pending = {s: v for s, v in self.pending.items() if now - v[1] < PENDING_TTL}
        verifier = _b64url(secrets.token_bytes(48))            # 64 chars, within PKCE's 43-128
        challenge = _b64url(hashlib.sha256(verifier.encode()).digest())
        state = secrets.token_urlsafe(24)
        self.pending[state] = (verifier, now)
        return AUTHORIZE_URL + "?" + urllib.parse.urlencode({
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": self.redirect_uri,
            "scope": SCOPES,
            "state": state,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "prompt": "consent",
        })

    def finish(self, code, state):
        """Exchange the code Discord sent back. Returns (tokens, user)."""
        entry = self.pending.pop(state or "", None)
        if not entry or time.time() - entry[1] > PENDING_TTL:
            raise AuthError("This login link isn't from this kosaksi.co window or has expired. Please log in again.")
        if not code:
            raise AuthError("Discord didn't send a login code. Please try again.")
        tokens = _request("POST", API + "/oauth2/token", form={
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri,
            "client_id": self.client_id,
            "code_verifier": entry[0],
        })
        tokens = self._stamp(tokens)
        return tokens, self.me(tokens["access_token"])

    def refresh(self, refresh_token):
        return self._stamp(_request("POST", API + "/oauth2/token", form={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": self.client_id,
        }))

    def me(self, access_token):
        u = _request("GET", API + "/users/@me", token=access_token)
        if not u.get("id"):
            raise AuthError("Discord didn't return your account.")
        return {k: u.get(k) for k in ("id", "username", "global_name", "avatar")}

    def revoke(self, token):
        try:
            _request("POST", API + "/oauth2/token/revoke", form={"token": token, "client_id": self.client_id})
        except AuthError:
            pass                    # logging out locally still works if Discord can't be reached

    @staticmethod
    def _stamp(tokens):
        if not tokens.get("access_token"):
            raise AuthError("Discord didn't return a login token.")
        return {"access_token": tokens["access_token"], "refresh_token": tokens.get("refresh_token"),
                "expires_at": int(time.time()) + int(tokens.get("expires_in") or 604800),
                "scope": tokens.get("scope", SCOPES)}
