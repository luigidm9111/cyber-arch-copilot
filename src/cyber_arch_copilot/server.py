"""Minimal HTTP service (stdlib only) exposing the rule engine as an action.

POST /review  JSON body: {"architecture": "<text>", "framework": "owasp_asvs"?, "format": "json|md"?}
GET  /health  -> {"status": "ok"}
Optional shared secret: set CAC_API_KEY and send it in the X-API-Key header.
Binds to 127.0.0.1 by default. Read-only: nothing is stored or modified.
"""
import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import engine, report as rep
from .model import ParseError, parse_architecture

MAX_BODY = 256 * 1024


def run_review(payload, controls=None):
    """Pure function used by the handler: payload dict -> (status_code, response dict)."""
    text = payload.get("architecture")
    if not isinstance(text, str) or not text.strip():
        return 400, {"error": "field 'architecture' (string) is required"}
    try:
        arch = parse_architecture(text)
    except ParseError as e:
        return 422, {"error": "invalid architecture: %s" % e}
    try:
        result = engine.review(arch, controls or engine.load_controls(), payload.get("framework"))
    except ValueError as e:
        return 400, {"error": str(e)}
    out = {"report": result}
    if payload.get("format") == "md":
        out["markdown"] = rep.to_markdown(result)
    return 200, out


def make_handler(api_key=None, controls=None):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _authorized(self):
            if not api_key:
                return True
            return hmac.compare_digest(self.headers.get("X-API-Key", ""), api_key)

        def do_GET(self):
            if self.path == "/health":
                self._send(200, {"status": "ok"})
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            if self.path != "/review":
                return self._send(404, {"error": "not found"})
            if not self._authorized():
                return self._send(401, {"error": "unauthorized"})
            try:
                n = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._send(400, {"error": "bad Content-Length"})
            if n <= 0 or n > MAX_BODY:
                return self._send(413 if n > MAX_BODY else 400, {"error": "body size not acceptable"})
            try:
                payload = json.loads(self.rfile.read(n))
                if not isinstance(payload, dict):
                    raise ValueError
            except ValueError:
                return self._send(400, {"error": "body must be a JSON object"})
            self._send(*run_review(payload, controls))

        def log_message(self, fmt, *args):  # keep request bodies/paths out of logs
            pass

    return Handler


def make_server(host="127.0.0.1", port=8080, api_key=None, controls=None):
    return ThreadingHTTPServer((host, port), make_handler(api_key, controls))


def serve(host="127.0.0.1", port=8080):
    srv = make_server(host, port, os.environ.get("CAC_API_KEY"))
    print("listening on http://%s:%d (POST /review, GET /health)" % srv.server_address)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
