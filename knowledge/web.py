"""Small same-origin browser adapter for a single local operator."""
import json
import secrets
import sqlite3
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import BoundedSemaphore, Lock

from .common import ROOT, Error, canonical, parse, read, require
from .workspace import Workspace, fields
from labs.workbook import BOOKS as NOTEBOOKS

ASSETS = {"/": ("index.html", "text/html"), "/app.css": ("app.css", "text/css"),
          "/chat.js": ("chat.js", "text/javascript"), "/chat.css": ("chat.css", "text/css"),
          "/workbook.js": ("workbook.js", "text/javascript"),
          "/path.js": ("path.js", "text/javascript"), "/path.css": ("path.css", "text/css"),
          "/app.js": ("app.js", "text/javascript"), "/books.svg": ("books.svg", "image/svg+xml"),
          "/ui.js": ("ui.js", "text/javascript"), "/library.js": ("library.js", "text/javascript"),
          "/practice.js": ("practice.js", "text/javascript"),
          "/learn.js": ("learn.js", "text/javascript"), "/learn.css": ("learn.css", "text/css"),
          "/icon.svg": ("icon.svg", "image/svg+xml")}


class LocalServer(ThreadingHTTPServer):
    def __init__(self, root, port):
        self.session = secrets.token_urlsafe(32)
        self.workspace = Workspace(root)
        self.writer = Lock()
        self.slots = BoundedSemaphore(12)
        super().__init__(("127.0.0.1", port), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.origin = "http://" + self.host

    def process_request(self, request, client_address):
        if self.slots.acquire(blocking=False):
            super().process_request(request, client_address)
        else:
            self.shutdown_request(request)

    def process_request_thread(self, request, client_address):
        try:
            request.settimeout(10)
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Neither prompts nor launch credentials belong in logs.

    def send_error(self, code, *args, **kwargs):
        self.respond(code, {"error": "Request rejected."})

    def headers_for(self, status, kind, length=None):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        if length is not None:
            self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self'; "
                         "img-src 'self'; connect-src 'self'; base-uri 'none'; "
                         "frame-ancestors 'none'; form-action 'none'")
        self.end_headers()

    def respond(self, status, result, kind="application/json"):
        if getattr(self, "streaming", False):
            return self.event(result if status != 200 else {"result": result})
        body = result if type(result) is bytes else canonical(result)
        self.headers_for(status, kind, len(body))
        if self.command != "HEAD":
            self.wfile.write(body)

    def event(self, data):
        self.wfile.write((json.dumps(data, allow_nan=False) + "\n").encode())

    def do_GET(self):
        if self.headers.get_all("Host") != [self.server.host]:
            return self.send_error(403)
        if self.path in ASSETS:
            name, kind = ASSETS[self.path]
            return self.respond(200, read(ROOT, "knowledge/static/" + name), kind)
        self.send_error(404)

    def do_POST(self):
        auth = self.headers.get_all("X-Session", [])
        if (self.headers.get_all("Host") != [self.server.host] or
                self.headers.get_all("Origin") != [self.server.origin] or
                len(auth) != 1 or not auth[0].isascii() or
                not secrets.compare_digest(auth[0], self.server.session)):
            return self.respond(403, {"error": "Open the private link printed by make app."})
        lengths = self.headers.get_all("Content-Length", [])
        if (self.headers.get_all("Content-Type") != ["application/json"] or
                "Transfer-Encoding" in self.headers or len(lengths) != 1 or
                not lengths[0].isascii() or not lengths[0].isdigit() or len(lengths[0]) > 6 or
                not 1 <= int(lengths[0]) <= {"/api/chat": 49152, "/api/search": 49152,
                                              "/api/raw": 196608}.get(self.path, 16384)
                or not self.path.startswith("/api/")):
            return self.send_error(400)
        try:
            raw = self.rfile.read(int(lengths[0]))
            require(len(raw) == int(lengths[0]), "Incomplete request.")
            data = parse(raw)
            if not self.server.writer.acquire(blocking=False):
                return self.respond(409, {"error": "Another operation is running. Try again shortly."})
            try:
                delta = None
                if self.path == "/api/chat" and self.headers.get("Accept") == "application/x-ndjson":
                    self.streaming = True
                    self.headers_for(200, "application/x-ndjson")
                    delta = lambda text: self.event({"text": text})
                if self.path == "/api/notebook":
                    # Jupyter saves learner edits and model outputs into these working files.
                    fields(data, filename=str)
                    require(data["filename"] in NOTEBOOKS.values(), "Unknown notebook.")
                    content = read(self.server.workspace.root, "labs/" + data["filename"])
                    result = {"text": content.decode("utf-8")}
                else:
                    result = self.server.workspace.dispatch(self.path[5:], data, on_text=delta)
            finally:
                self.server.writer.release()
        except (BrokenPipeError, ConnectionResetError):
            return
        except Error as exc:
            return self.respond(400, {"error": str(exc)})
        except (ValueError, TypeError, KeyError, IndexError):
            return self.respond(400, {"error": "Check the submitted values and local files."})
        except (OSError, sqlite3.Error, ImportError):
            return self.respond(500, {"error": "Check local permissions, dependencies and library state."})
        self.respond(200, result)


def serve(root, port):
    require(1024 <= port <= 65535, "Choose a port between 1024 and 65535.")
    try:
        server = LocalServer(root, port)
    except OSError as exc:
        raise Error(f"Cannot bind 127.0.0.1:{port}. Check for another running workspace.") from exc
    with server:
        print("Open this private link in your browser. Keep it local. Ctrl+C stops the app.",
              file=sys.stderr)
        print(f"{server.origin}/#session={server.session}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
