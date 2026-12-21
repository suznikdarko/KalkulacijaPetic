import os
import sys
import json
import mimetypes
import threading
import webbrowser
import urllib.parse
import urllib.request
from email.utils import formatdate

import save_server
from petric_launcher import inject_shared_zaloga_state

PORT = 8096
ZALOGA_CANDIDATES = ("ZALOGA_MATERIALA v32.html", "ZALOGA_MATERIALA v30.html")


def get_zaloga_target():
    """Find the folder and filename containing ZALOGA_MATERIALA v32.html (or v30 fallback)."""
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
    else:
        exe_dir = os.path.dirname(os.path.abspath(__file__))

    candidates = [
        exe_dir,
        r"\\server-2012\SIMON",
        r"S:\DARKO\KalkulacijaPetric",
        r"\\server-2012\Srecko\DARKO\KalkulacijaPetric",
        r"C:\DARKO\KalkulacijaPetric",
    ]
    for fname in ZALOGA_CANDIDATES:
        for path in candidates:
            try:
                if path and os.path.isfile(os.path.join(path, fname)):
                    return os.path.abspath(path), fname
            except Exception:
                pass
    return exe_dir, ZALOGA_CANDIDATES[0]


ZALOGA_DIR, ZALOGA_HTML = get_zaloga_target()

mimetypes.add_type("text/html; charset=utf-8", ".html")
mimetypes.add_type("application/javascript; charset=utf-8", ".js")
mimetypes.add_type("text/css; charset=utf-8", ".css")
mimetypes.add_type("application/json; charset=utf-8", ".json")
mimetypes.add_type("image/svg+xml", ".svg")


class ZalogaHandler(save_server.SaveHandler):
    def _serve_file(self, full_path):
        try:
            if not os.path.isfile(full_path):
                return False
            ctype, _ = mimetypes.guess_type(full_path)
            if not ctype:
                ctype = "application/octet-stream"
            elif ctype.startswith(("text/", "application/javascript", "application/json")) and "charset=" not in ctype:
                ctype += "; charset=utf-8"

            st = os.stat(full_path)
            with open(full_path, "rb") as f:
                data = f.read()

            bname = os.path.basename(full_path).lower()
            if bname.startswith("zaloga_materiala") and bname.endswith(".html"):
                data = inject_shared_zaloga_state(data)

            self.send_response(200)
            self.send_cors_headers()
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Last-Modified", formatdate(st.st_mtime, usegmt=True))
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.end_headers()
            self.wfile.write(data)
            return True
        except (ConnectionAbortedError, BrokenPipeError, ConnectionResetError):
            return True
        except Exception:
            return False

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        route = urllib.parse.unquote(parsed.path).strip()
        route_lower = route.rstrip("/").lower()

        if route_lower == "/health":
            self._send_json({
                "status": "active",
                "app": "zaloga",
                "zaloga_dir": ZALOGA_DIR,
                "zaloga_store": save_server.get_zaloga_store_path(),
            })
            return

        if route_lower == "/api/store" or route_lower.startswith("/api/store/"):
            return super().do_GET()

        if route in ("", "/"):
            target = os.path.join(ZALOGA_DIR, ZALOGA_HTML)
            if self._serve_file(target):
                return

        clean_rel = route.lstrip("/\\")
        if clean_rel:
            full_path = os.path.abspath(os.path.join(ZALOGA_DIR, clean_rel))
            try:
                if os.path.commonpath([ZALOGA_DIR, full_path]) == ZALOGA_DIR:
                    if self._serve_file(full_path):
                        return
            except Exception:
                pass

        return super().do_GET()


def check_existing_zaloga_server():
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/health")
        with urllib.request.urlopen(req, timeout=0.6) as resp:
            if resp.status == 200:
                info = json.loads(resp.read().decode("utf-8", errors="ignore"))
                if info.get("app") == "zaloga":
                    return True
    except Exception:
        pass
    return False


def open_zaloga_in_browser():
    url = f"http://127.0.0.1:{PORT}/{urllib.parse.quote(ZALOGA_HTML)}"
    webbrowser.open(url)


def run_zaloga_launcher():
    if check_existing_zaloga_server():
        open_zaloga_in_browser()
        return

    try:
        server = save_server.ThreadingHTTPServer(("127.0.0.1", PORT), ZalogaHandler)
    except OSError:
        open_zaloga_in_browser()
        return

    threading.Timer(0.25, open_zaloga_in_browser).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    run_zaloga_launcher()
