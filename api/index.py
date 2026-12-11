from http.server import BaseHTTPRequestHandler
import json
import time
import pyotp
import urllib.parse

DEFAULT_SECRET = "PDBNZJCAZTKWO6SG"

def get_code(secret: str = DEFAULT_SECRET) -> dict:
    totp = pyotp.TOTP(secret.upper().strip())
    code = totp.now()
    remaining = totp.interval - (int(time.time()) % totp.interval)
    return {
        "code": code,
        "remaining_seconds": remaining,
        "secret": secret.upper().strip(),
        "timestamp": int(time.time())
    }

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path.rstrip("/")

        if path in ("", "/"):
            body = {
                "endpoints": {
                    "/api": "current code for hardcoded secret",
                    "/api?secret=XXXX": "code for any base32 secret"
                }
            }
            self._json(200, body)
            return

        # /api or /api/
        qs = urllib.parse.parse_qs(parsed.query)
        secret = qs.get("secret", [DEFAULT_SECRET])[0]

        try:
            self._json(200, get_code(secret))
        except Exception as e:
            self._json(400, {"error": str(e)})

    def _json(self, status: int, data: dict):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass
