"""Local-only development WSGI preview; not a production ingress server."""
import argparse
import html
import json
import os
from wsgiref.simple_server import make_server, WSGIRequestHandler

from .appforge import Gateway
from .catalog import describe
from .engine import MAX_BYTES
from .replay import SQLiteReplay

def dashboard():
    rows = "".join(
        "<tr><td>" + html.escape(r["id"]) + "</td><td>" +
        html.escape(r["label"]) + "</td><td>" + html.escape(r["reason"]) + "</td></tr>"
        for r in describe()["profiles"]["engineering"])
    return ("<!doctype html><html lang='en'><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            "<title>Forge Studio</title><style>body{background:#101827;color:#e5edf9;"
            "font:16px system-ui;margin:2rem}table{border-collapse:collapse;width:100%}"
            "td,th{padding:.75rem;border-bottom:1px solid #53637a;text-align:left}"
            "a{color:#8be9ef}</style><main><h1>Forge Studio ULTRA</h1>"
            "<p>Offline catalog · 14 rules · read-only · webhook profile configured by operator</p>"
            "<p><a href='/catalog'>JSON catalog</a></p><table><thead><tr>"
            "<th scope='col'>Rule</th><th scope='col'>Label</th><th scope='col'>Reason</th>"
            "</tr></thead><tbody>" + rows + "</tbody></table></main></html>").encode()

def application(gateway):
    def app(env, start_response):
        def respond(status, data, content_type="application/json"):
            raw = data if isinstance(data, bytes) else json.dumps(data).encode()
            start_response(status, [("Content-Type", content_type),
                ("Content-Length", str(len(raw))), ("Cache-Control", "no-store"),
                ("X-Content-Type-Options", "nosniff"),
                ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'")])
            return [raw]
        method, path = env.get("REQUEST_METHOD"), env.get("PATH_INFO")
        if method == "GET" and path == "/":
            return respond("200 OK", dashboard(), "text/html; charset=utf-8")
        if method == "GET" and path == "/catalog":
            return respond("200 OK", describe())
        if method != "POST" or path != "/webhook":
            return respond("404 Not Found", {"error": "not found"})
        length = env.get("CONTENT_LENGTH", "")
        if not isinstance(length, str) or not length.isascii() or not length.isdecimal() or len(length) > 10:
            return respond("400 Bad Request", {"error": "invalid length"})
        size = int(length)
        if size > MAX_BYTES:
            return respond("413 Payload Too Large", {"error": "body too large"})
        if env.get("CONTENT_TYPE", "").split(";")[0].strip().lower() != "application/json":
            return respond("415 Unsupported Media Type", {"error": "JSON required"})
        try:
            raw = env["wsgi.input"].read(size)
            if len(raw) != size:
                raise ValueError("truncated")
            report = gateway.preview(env.get("HTTP_X_GITHUB_EVENT"), raw,
                                     env.get("HTTP_X_HUB_SIGNATURE_256"))
            return respond("200 OK", report)
        except PermissionError:
            return respond("403 Forbidden", {"error": "denied"})
        except (ValueError, RecursionError):
            return respond("400 Bad Request", {"error": "invalid event"})
        except RuntimeError:
            return respond("503 Service Unavailable", {"error": "replay storage or capacity unavailable"})
    return app

class QuietHandler(WSGIRequestHandler):
    def log_message(self, fmt, *args):
        pass

def main():
    parser = argparse.ArgumentParser(description="Loopback-only Forge development studio")
    parser.add_argument("--installation", type=int, required=True)
    parser.add_argument("--repository-id", type=int, required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--profile", choices=["classic", "engineering"], default="classic")
    parser.add_argument("--replay-db", help="Dedicated trusted local SQLite file")
    parser.add_argument("--capacity", type=int, default=4096)
    args = parser.parse_args()
    try:
        replay = SQLiteReplay(args.replay_db, args.capacity) if args.replay_db else None
        gateway = Gateway(os.getenv("WEBHOOK_SECRET", "").encode(),
                          {(args.installation, args.repository_id): args.repo},
                          args.capacity, replay=replay, profile=args.profile)
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    with make_server("127.0.0.1", args.port, application(gateway),
                     handler_class=QuietHandler) as server:
        print("Forge Studio: http://127.0.0.1:" + str(server.server_port), flush=True)
        server.serve_forever()

if __name__ == "__main__":
    main()
