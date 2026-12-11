"""RSP-TST-060 desktop Safari experiment using the system WebDriver."""

from contextlib import contextmanager
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import socket
import subprocess
import sys
import threading
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from urllib.parse import urlsplit


@contextmanager
def serve(directory):
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args):
            super().__init__(*args, directory=directory)

        def end_headers(self):
            if urlsplit(self.path).query == "scripts=blocked":
                self.send_header("Content-Security-Policy", "script-src 'none'")
            super().end_headers()

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def exercise(origin, driver):
    def call(method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        request = Request(driver + path, data=data, method=method,
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=30) as answer:
            return json.load(answer)["value"]

    for attempt in range(50):
        try:
            call("GET", "/status")
            break
        except URLError:
            if attempt == 49:
                raise
            time.sleep(.1)
    info = call("POST", "/session", {"capabilities": {"alwaysMatch": {"browserName": "safari"}}})
    session = f'/session/{info["sessionId"]}'
    identity = hashlib.sha256(b"ALL-EXE-001").hexdigest()
    start = time.monotonic()
    try:
        call("POST", session + "/window/rect", {"width": 540, "height": 800})
        call("POST", session + "/url", {"url": f"{origin}/artifacts/{identity}.html"})
        for attempt in range(50):
            observation = call("POST", session + "/execute/sync", {"args": [], "script": """
                return {
                    title: document.querySelector("h1").textContent,
                    normalized: document.querySelector("#normalized + pre").textContent,
                    interactive: document.querySelector("#interactive")?.textContent,
                    skip: document.querySelector(".skip").textContent,
                };
            """})
            if "Exact directed edges" in observation["interactive"]:
                break
            time.sleep(.1)
        assert observation["title"] == "Illustrative readiness run", observation
        assert "ALL-EXE-001" in observation["normalized"], observation
        assert "Exact directed edges" in observation["interactive"], observation
        assert observation["skip"] == "Skip to content", observation
        keyboard = call("POST", session + "/execute/sync", {"args": [], "script": """
            const link = document.querySelector(".skip");
            link.focus();
            return document.activeElement === link && link.getBoundingClientRect().top >= 0;
        """})
        assert keyboard, "Focused skip link is outside the viewport"
        call("POST", session + "/actions", {"actions": [{
            "type": "key", "id": "keyboard", "actions": [
                {"type": "keyDown", "value": "\ue007"}, {"type": "keyUp", "value": "\ue007"},
            ],
        }]})
        current_url = call("GET", session + "/url")
        assert current_url.endswith("#main"), current_url
        call("POST", session + "/url", {"url": f"{origin}/artifacts/{identity}.html?scripts=blocked"})
        static = call("POST", session + "/execute/sync", {"args": [], "script": """
            return document.querySelector("#interactive").childElementCount === 0 &&
                   document.querySelector("#normalized + pre").textContent.includes("ALL-EXE-001") &&
                   Number.isInteger(window.innerWidth);
        """})
        assert static, "Script-blocked Safari did not show the static detail"
        print(json.dumps({"capabilities": info["capabilities"], "focused_skip_link": keyboard,
                          "script_blocked_static_detail": static,
                          "elapsed_ms": round(1000 * (time.monotonic() - start))}))
    finally:
        call("DELETE", session)


if __name__ == "__main__":
    with socket.socket() as socket:
        socket.bind(("127.0.0.1", 0))
        port = socket.getsockname()[1]
    with serve(Path(sys.argv[1])) as origin, subprocess.Popen(["/usr/bin/safaridriver", "-p", str(port)]) as process:
        try:
            exercise(origin, f"http://127.0.0.1:{port}")
        except Exception as error:
            if hasattr(error, "read"):
                detail = error.read(2048).decode("utf-8", "replace")
            else:
                detail = str(error)[:2048]
            annotation = detail.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print("::error::Safari WebDriver " + annotation, file=sys.stderr)
            raise
        finally:
            process.terminate()
