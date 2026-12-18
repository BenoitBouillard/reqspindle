"""Foreground loopback consultation of the latest verified portal."""

from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import shutil
import sys
import tempfile
from threading import Lock, Thread
import time

from .build import BuildRequest, build_project
from .portal.inventory import MANIFEST, path_parts
from .portal.options import PortalOverrides
from .preview_inputs import PreviewInputs

POLL_SECONDS = 1.0
QUIET_SECONDS = 0.5
STATUS_ROUTE = "__reqspindle/status.json"
SCRIPT_ROUTE = "__reqspindle/refresh.js"
REFRESH = b"""
(() => {
    const generation = Number(document.currentScript.dataset.previewGeneration);
    async function check() {
        try {
            const response = await fetch('/__reqspindle/status.json', {cache: 'no-store'});
            if (!response.ok) return;
            const current = await response.json();
            if (current.generation !== generation) {
                location.reload();
                return;
            }
            let notice = document.getElementById('reqspindle-preview-error');
            if (!notice && current.error) {
                notice = document.createElement('p');
                notice.id = 'reqspindle-preview-error';
                notice.setAttribute('role', 'status');
                document.body.prepend(notice);
            }
            if (notice) {
                notice.hidden = !current.error;
                notice.textContent = current.error
                    ? (generation ? 'Stale preview: ' : 'Preview unavailable: ') + current.error
                    : '';
            }
        } catch {
            // The foreground process may have stopped while this tab was open.
        }
    }
    window.addEventListener('pageshow', check);
    window.setInterval(check, 1000);
})();
"""


@dataclass(frozen=True)
class Portal:
    directory: Path
    files: frozenset[str]


class PreviewServer(ThreadingHTTPServer):
    def __init__(self, port):
        self.lock = Lock()
        self.current = None
        self.generation = 0
        self.error = None
        super().__init__(("127.0.0.1", port), PreviewHandler)

    def update(self, portal, error):
        with self.lock:
            self.error = error
            if portal is not None:
                previous = self.current
                self.current = portal
                self.generation += 1
            else:
                previous = None
        if previous is not None:
            shutil.rmtree(previous.directory)


class PreviewHandler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def log_message(self, *_):
        pass

    def _respond(self, code, content_type, length):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()

    def _bytes(self, code, content_type, body):
        self._respond(code, content_type, len(body))
        if self.command == "GET":
            self.wfile.write(body)

    @staticmethod
    def _script(generation):
        return (f'<script src="/{SCRIPT_ROUTE}" data-preview-generation="{generation}" defer></script>'
                ).encode("ascii")

    def do_GET(self):
        server = self.server
        port = server.server_port
        if self.headers.get_all("Host") not in ([f"127.0.0.1:{port}"], [f"localhost:{port}"]):
            self._bytes(400, "text/plain", b"Invalid preview host")
            return
        path = self.path.partition("?")[0]
        logical = path[1:] + ("index.html" if path.endswith("/") else "")
        try:
            if not path.startswith("/"):
                raise ValueError("Invalid preview path")
            path_parts(logical)
        except ValueError:
            self._bytes(404, "text/plain", b"Unknown preview path")
            return

        stream = None
        with server.lock:
            generation = server.generation
            portal = server.current
            if logical == STATUS_ROUTE:
                payload = json.dumps({"generation": generation, "error": server.error}).encode("utf-8")
            elif logical == SCRIPT_ROUTE:
                payload = REFRESH
            elif portal is not None and logical in portal.files:
                # Pin the response bytes before an activation can retire the tree.
                stream = (portal.directory / logical).open("rb")
        if logical == STATUS_ROUTE:
            self._bytes(200, "application/json", payload)
        elif logical == SCRIPT_ROUTE:
            self._bytes(200, "text/javascript", payload)
        elif stream is None:
            message = b"Preview unavailable" if portal is None else b"This portal page is unavailable"
            body = (b'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>' +
                    message + b'</title>' + self._script(generation) + b'</head><body><main><h1>' +
                    message + b'</h1><p><a href="/">Open the current portal</a></p></main></body></html>')
            self._bytes(503 if portal is None else 404, "text/html; charset=utf-8", body)
        else:
            with stream:
                if logical.endswith(".html"):
                    html = stream.read().replace(b"</head>", self._script(generation) + b"</head>", 1)
                    self._bytes(200, "text/html; charset=utf-8", html)
                else:
                    self._respond(200, mimetypes.guess_type(logical)[0] or "application/octet-stream",
                                  os.fstat(stream.fileno()).st_size)
                    if self.command == "GET":
                        shutil.copyfileobj(stream, self.wfile)

    do_HEAD = do_GET


def _regenerate(project, output, notify):
    result = {}

    def encode(report):
        result.update(report)
        return b""

    code = build_project(BuildRequest(project, PortalOverrides(str(output))), lambda _: 0,
                         encode=encode, notify=notify)
    if code != 0:
        diagnostics = result.get("diagnostics", {})
        errors = diagnostics.get("portal") or diagnostics.get("engineering") or ()
        codes = sorted({item["code"] for item in errors if item.get("severity") == "error"})
        return None, ", ".join(codes) or "Portal generation failed."
    manifest = json.loads((output / MANIFEST).read_bytes())
    return Portal(output, frozenset({MANIFEST, *(row["path"] for row in manifest["inventory"])})), None


def _watch(project, scratch, server, notify):
    monitor = PreviewInputs(project)
    observed = None
    deadline = time.monotonic()
    attempt = 0
    while True:
        current = monitor.sample()
        if observed is not None and current != observed:
            deadline = time.monotonic() + QUIET_SECONDS
        observed = current
        now = time.monotonic()
        if deadline is not None and now >= deadline:
            attempt += 1
            portal, error = _regenerate(project, scratch / str(attempt), notify)
            server.update(portal, error)
            if error:
                notify(error)
            deadline = None
            continue
        wait = POLL_SECONDS if deadline is None else min(POLL_SECONDS, max(0, deadline - time.monotonic()))
        time.sleep(wait)


def serve(project, port):
    project = project.resolve()

    def notify(message):
        print(message, file=sys.stderr, flush=True)

    try:
        with PreviewServer(port) as server, tempfile.TemporaryDirectory(prefix="reqspindle-preview-") as directory:
            scratch = Path(directory).resolve()
            if scratch.is_relative_to(project):
                raise OSError("Preview storage must be outside the selected project")
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                print(f"Serving ReqSpindle at http://127.0.0.1:{server.server_port}/", flush=True)
                _watch(project, scratch, server, notify)
            except KeyboardInterrupt:
                return 0
            finally:
                server.shutdown()
                worker.join()
    except OSError as exc:
        notify(f"Live preview failed on port {port}: {exc}")
        return 2
