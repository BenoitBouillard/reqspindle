"""Collect explicitly allowed raster bytes through confined source handles."""

from base64 import b64encode
from contextlib import ExitStack
from dataclasses import dataclass
from hashlib import new, sha256
from io import BytesIO
from pathlib import PurePosixPath
from posixpath import dirname, join, normpath
import re
from urllib.parse import unquote, urlsplit
from struct import error as StructError

from PIL import Image

from ..filesystem import safe_segment
from ..git_source import _isolated_git
from ..report import Problem
from .render import Media, markdown_parser

MAX_BYTES = 8 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
MAX_PIXELS = 16_000_000
FORMATS = {".png": "PNG", ".jpeg": "JPEG", ".jpg": "JPEG", ".webp": "WEBP"}
EXTENSIONS = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}


def reference(source, value, *, allow_parent=False):
    if re.search(r"%(?![0-9a-f]{2})|%(?:2f|5c)", value, re.I):
        return None
    try:
        split = urlsplit(value)
        path = unquote(split.path, errors="strict")
    except (ValueError, UnicodeError):
        return None
    if split.scheme or split.netloc or split.query or split.fragment or not path or path.startswith("/"):
        return None
    if not all(safe_segment(part) or part == "." or (allow_parent and part == "..")
               for part in path.split("/")):
        return None
    logical = normpath(join(dirname(source), path))
    return logical if allowed_path(logical) else None


def allowed_path(path):
    return all(safe_segment(part) and part.casefold() != ".git" for part in path.split("/"))


def resource_route(resource):
    return f'media/{resource["sha256"]}.{EXTENSIONS[resource["media_type"]]}'


def _read(root, path, limit=MAX_BYTES):
    with ExitStack() as stack:
        current = root
        *parents, leaf = path.split("/")
        for name in parents:
            current = stack.enter_context(current.directory(name))
            if current.contains(".git"):
                raise Problem("PATH_UNSAFE")
        stream, info = stack.enter_context(current.file(leaf))
        if not 0 < info.st_size <= min(MAX_BYTES, limit):
            raise ValueError("Invalid raster size")
        data = stream.read(min(MAX_BYTES, limit) + 1)
        if len(data) != info.st_size:
            raise ValueError("Raster size changed")
        return data


def _validate(data, kind):
    with Image.open(BytesIO(data), formats=[kind]) as image:
        if image.width * image.height > MAX_PIXELS or max(image.size) > 8192 or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Raster dimensions or frame count exceed limits")
        image.verify()
    with Image.open(BytesIO(data), formats=[kind]) as image:
        image.load()


@dataclass
class MediaBudget:
    consumed: int = 0


def committed_paths(root, commit, payloads):
    """Logical paths whose bytes equal the blob recorded at the observed HEAD."""
    matched = set()
    if not payloads:
        return matched
    try:
        with _isolated_git(root) as (git, args, _, head, _):
            if head == commit:
                algorithm = "sha1" if len(head) == 40 else "sha256"
                for path, data in payloads.items():
                    oid = new(algorithm, f"blob {len(data)}\0".encode() + data).hexdigest().encode()
                    lines = git("--literal-pathspecs", *args, "ls-tree", "-z", head,
                                "--", path).stdout.split(b"\0")
                    metadata = lines[0].partition(b"\t")[0].split()
                    if metadata in ([b"100644", b"blob", oid], [b"100755", b"blob", oid]):
                        matched.add(path)
    except (OSError, Problem):
        pass
    return matched


def collect(root, report, allowed, *, budget=None, documents=()):
    graph = report["graph"]
    if not graph or not allowed:
        return {}, []
    wanted = set(allowed)
    referenced = set()
    parser = markdown_parser()
    bodies = [(entry["location"]["path"], entry["record"].get("body", ""), False)
              for entry in graph["artifacts"]]
    bodies.extend((path, text, True) for path, text in documents)
    for origin, body, parent in bodies:
        for token in parser.parse(body):
            for child in token.children or ():
                if child.type == "image":
                    path = reference(origin, child.attrGet("src") or "", allow_parent=parent)
                    if path in wanted:
                        referenced.add(path)

    results, payloads, resources = {}, {}, []
    source = report["sources"][0]
    total = 0
    for path in sorted(referenced):
        kind = FORMATS.get(PurePosixPath(path).suffix.lower())
        try:
            if not kind:
                raise ValueError("Unsupported raster type")
            data = _read(root, path) if budget is None else _read(root, path, MAX_TOTAL - budget.consumed)
            if budget is not None:
                budget.consumed += len(data)
            elif total + len(data) > MAX_TOTAL:
                raise ValueError("Raster budget exceeded")
            _validate(data, kind)
        except (OSError, ValueError, SyntaxError, EOFError, StructError, Problem, Image.DecompressionBombError):
            results[path] = Media(status="Image missing, unsafe or outside raster limits")
            continue
        total += len(data)
        resource = {"source": source["key"], "path": path, "media_type": f"image/{kind.lower()}",
                    "size": len(data), "sha256": sha256(data).hexdigest(), "provenance": "unknown"}
        route = resource_route(resource)
        results[path] = Media(url=f"../{route}")
        payloads[route] = data
        resources.append({"status": "included", "resource": resource, "bytes_base64": b64encode(data).decode("ascii")})

    matched = committed_paths(root, source["commit"], {
        item["resource"]["path"]: payloads[resource_route(item["resource"])] for item in resources})
    for item in resources:
        if item["resource"]["path"] in matched:
            item["resource"]["provenance"] = "committed_match"
    return results, resources
