import json
import mimetypes
import os
import pathlib
import socket
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from playwright.sync_api import sync_playwright

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
MAIN_HTML = "PETRIČ.KALKULACIJE2.html"

mimetypes.add_type("text/html; charset=utf-8", ".html")
mimetypes.add_type("application/javascript; charset=utf-8", ".js")
mimetypes.add_type("text/css; charset=utf-8", ".css")
mimetypes.add_type("application/json; charset=utf-8", ".json")
mimetypes.add_type("image/svg+xml", ".svg")


class InMemoryStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.data = {}
        self.mtime = time.time()


class TestAppHandler(BaseHTTPRequestHandler):
    store: InMemoryStore = None
    root_dir: pathlib.Path = ROOT_DIR

    def log_message(self, format, *args):
        # Silence HTTP access logs during pytest runs
        pass

    def _send_json(self, code, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        route = urllib.parse.unquote(parsed.path).strip()
        route_lower = route.rstrip("/").lower()

        if route in ("", "/"):
            return self._send_json(200, {"status": "active", "static_files": True, "test_mode": True})

        if route_lower == "/api/store":
            with self.store.lock:
                return self._send_json(200, {
                    "status": "ok",
                    "store": dict(self.store.data),
                    "mtime": self.store.mtime,
                })

        if route_lower in ("/list", "/api/list"):
            return self._send_json(200, {"projects": [], "files": []})

        if route_lower in ("/zaloga", "/api/zaloga"):
            return self._send_json(200, {"items": [], "status": "ok"})

        if route_lower in ("/read", "/api/read"):
            return self._send_json(404, {"error": "not found in test mode"})

        rel = route.lstrip("/\\")
        try:
            full_path = (self.root_dir / rel).resolve()
            if self.root_dir.resolve() not in full_path.parents and full_path != self.root_dir.resolve():
                self.send_error(403)
                return
            if not full_path.is_file():
                self.send_error(404)
                return

            ctype, _ = mimetypes.guess_type(str(full_path))
            if not ctype:
                ctype = "application/octet-stream"
            elif ctype.startswith(("text/", "application/javascript", "application/json")) and "charset=" not in ctype:
                ctype += "; charset=utf-8"

            data = full_path.read_bytes()
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        except (ConnectionAbortedError, BrokenPipeError, ConnectionResetError):
            pass

    def do_PUT(self):
        parsed = urllib.parse.urlparse(self.path)
        route = urllib.parse.unquote(parsed.path).strip()
        if route.startswith("/api/store/"):
            key = urllib.parse.unquote(route[len("/api/store/"):])
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length).decode("utf-8", errors="ignore")
            try:
                payload = json.loads(body) if body else {}
                value = payload.get("value", body)
            except Exception:
                value = body
            with self.store.lock:
                self.store.data[key] = value
                self.store.mtime = time.time()
                mtime = self.store.mtime
            return self._send_json(200, {"status": "ok", "mtime": mtime})
        return self._send_json(404, {"error": "unknown endpoint"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length:
            self.rfile.read(length)
        return self._send_json(200, {"status": "ok", "test_mode": True})

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        route = urllib.parse.unquote(parsed.path).strip()
        if route.startswith("/api/store/"):
            key = urllib.parse.unquote(route[len("/api/store/"):])
            with self.store.lock:
                self.store.data.pop(key, None)
                self.store.mtime = time.time()
                mtime = self.store.mtime
            return self._send_json(200, {"status": "ok", "mtime": mtime})
        return self._send_json(200, {"status": "ok"})


def pytest_addoption(parser):
    parser.addoption(
        "--headed-browser",
        action="store_true",
        default=False,
        help="Run Playwright Chromium in visible (headed) mode.",
    )
    parser.addoption(
        "--slow-mo",
        type=int,
        default=0,
        help="Slow down Playwright actions by N milliseconds.",
    )


@pytest.fixture(scope="session")
def app_server():
    store = InMemoryStore()

    class BoundHandler(TestAppHandler):
        pass

    BoundHandler.store = store
    BoundHandler.root_dir = ROOT_DIR

    server = ThreadingHTTPServer(("127.0.0.1", 0), BoundHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield {
        "base_url": f"http://127.0.0.1:{port}",
        "store": store,
    }
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="session")
def browser(request):
    headed = request.config.getoption("--headed-browser") or os.environ.get("HEADED") == "1"
    slow_mo = request.config.getoption("--slow-mo") or int(os.environ.get("SLOW_MO", "0"))
    with sync_playwright() as p:
        b = p.chromium.launch(headless=not headed, slow_mo=slow_mo)
        yield b
        b.close()


@pytest.fixture()
def app_page(browser, app_server):
    context = browser.new_context(viewport={"width": 1480, "height": 940})

    # Isolate tests completely from live port 8095 / LAN servers / slow font CDNs
    def handle_external(route):
        url = route.request.url
        if any(host in url for host in (":8095", ":8096", "192.168.0.154", "server-2012", "Prodaja-pc")):
            if "/api/store" in url:
                route.fulfill(
                    status=200,
                    content_type="application/json",
                    headers={"Access-Control-Allow-Origin": "*"},
                    body=json.dumps({"status": "ok", "store": {}, "mtime": 1}),
                )
            elif "/list" in url:
                route.fulfill(
                    status=200,
                    content_type="application/json",
                    headers={"Access-Control-Allow-Origin": "*"},
                    body=json.dumps({"projects": [], "files": []}),
                )
            elif "/zaloga" in url:
                route.fulfill(
                    status=200,
                    content_type="application/json",
                    headers={"Access-Control-Allow-Origin": "*"},
                    body=json.dumps({"items": [], "status": "ok"}),
                )
            else:
                route.fulfill(
                    status=200,
                    content_type="application/json",
                    headers={"Access-Control-Allow-Origin": "*"},
                    body=json.dumps({"status": "active", "test_mode": True}),
                )
            return
        if "fonts.googleapis.com" in url or "fonts.gstatic.com" in url:
            route.abort()
            return
        route.continue_()

    context.route("**/*", handle_external)

    page = context.new_page()
    page.set_default_timeout(6000)
    page_errors = []
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))

    url = f"{app_server['base_url']}/{urllib.parse.quote(MAIN_HTML)}"
    page.goto(url, wait_until="domcontentloaded")
    page.wait_for_selector("#tabsNavbar .tab-item")
    # Ensure initial active frame (pola) finishes loading
    page.frame_locator("#iframe_pola").locator("#quantity").wait_for(state="attached", timeout=15000)

    page._test_errors = page_errors
    yield page

    errors = list(page_errors)
    context.close()
    assert not errors, f"Uncaught JS pageerror(s) detected: {errors}"
