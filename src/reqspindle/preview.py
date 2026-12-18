"""Foreground loopback consultation of the latest verified portal."""

from contextlib import ExitStack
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

from . import filesystem as fs
from .build import BuildRequest, build_project
from .configuration import CONFIG_PATH, read_common
from .portal.inventory import MANIFEST, path_parts
from .portal.options import PortalOverrides, resolve_portal_options
from .preview_inputs import PreviewInputs, preview_temporary_root
from .report import Problem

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
    storage: tempfile.TemporaryDirectory


def _reserve_portal(base, pending):
    storage = tempfile.TemporaryDirectory(prefix="reqspindle-preview-", dir=base)
    return Path(pending.enter_context(storage)) / "portal", storage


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
            previous.storage.cleanup()

    def relocate(self, base):
        """Move live output before inspecting sources that now cover its old parent."""
        with ExitStack() as pending, self.lock:
            previous = self.current
            if previous is None or previous.directory.parent.parent == base:
                return
            directory, storage = _reserve_portal(base, pending)
            shutil.copytree(previous.directory, directory)
            self.current = Portal(directory, previous.files, storage)
            pending.pop_all()
        previous.storage.cleanup()

    def server_close(self):
        super().server_close()
        with self.lock:
            previous, self.current = self.current, None
        if previous is not None:
            previous.storage.cleanup()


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


def _regenerate(project, notify, prepare_storage):
    result = {}

    def encode(report):
        result.update(report)
        return b""

    with ExitStack() as stack, ExitStack() as pending:
        try:
            root = fs.anchor_directory(project, stack)
            common = read_common(root)
            resolve_portal_options(common, PortalOverrides())
            temporary = preview_temporary_root(root, common)
            if fs.stat_signature(root.stat(CONFIG_PATH)) != common.file_binding:
                raise Problem("INPUT_UNREADABLE")
            prepare_storage(temporary)
            output, storage = _reserve_portal(temporary, pending)
            request = BuildRequest(project, PortalOverrides(str(output)), configuration_binding=common.file_binding)
            with fs.use_temporary_root(temporary):
                code = build_project(request, lambda _: 0, encode=encode, notify=notify)
        except FileNotFoundError:
            return None, "CONFIG_MISSING"
        except Problem as exc:
            return None, str(exc)
        except OSError:
            return None, "PREVIEW_STORAGE_UNAVAILABLE"
        if code != 0:
            diagnostics = result.get("diagnostics", {})
            errors = diagnostics.get("portal") or diagnostics.get("engineering") or ()
            codes = sorted({item["code"] for item in errors if item.get("severity") == "error"})
            return None, ", ".join(codes) or "Portal generation failed."
        manifest = json.loads((output / MANIFEST).read_bytes())
        files = frozenset({MANIFEST, *(row["path"] for row in manifest["inventory"])})
        pending.pop_all()
        return Portal(output, files, storage), None


def _watch(project, server, notify):
    monitor = PreviewInputs(project)
    observed = None
    deadline = time.monotonic()
    while True:
        current = monitor.sample(server.relocate)
        if observed is not None and current != observed:
            deadline = time.monotonic() + QUIET_SECONDS
        observed = current
        now = time.monotonic()
        if deadline is not None and now >= deadline:
            portal, error = _regenerate(project, notify, server.relocate)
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
        with PreviewServer(port) as server:
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                print(f"Serving ReqSpindle at http://127.0.0.1:{server.server_port}/", flush=True)
                _watch(project, server, notify)
            except KeyboardInterrupt:
                return 0
            finally:
                server.shutdown()
                worker.join()
    except OSError as exc:
        notify(f"Live preview failed on port {port}: {exc}")
        return 2
