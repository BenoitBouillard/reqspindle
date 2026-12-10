"""Read only explicitly admitted, referenced, bounded static media."""

from base64 import b64decode, b64encode
from fnmatch import fnmatchcase
from hashlib import sha256
from io import BytesIO
from pathlib import PurePosixPath
import re
import warnings
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from PIL import Image, UnidentifiedImageError

from ..filesystem import patterns, read_input, safe_segment
from ..git_source import committed_media_classifier
from ..report import Problem

MEDIA_LIMIT = 8 * 1024 * 1024
TOTAL_MEDIA_LIMIT = 64 * 1024 * 1024
MEDIA_COUNT_LIMIT = 512
PIXEL_LIMIT = 16_777_216
TOTAL_PIXELS = 134_217_728
MAX_DIMENSION = 8192
MEDIA_TYPES = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}
MEDIA_EXTENSIONS = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}
OMISSION_FROM_READ = {
    "PATH_UNSAFE": "RESOURCE_UNAUTHORIZED",
    "INPUT_FILE_LIMIT": "RESOURCE_LIMIT",
    "INPUT_TOTAL_LIMIT": "RESOURCE_LIMIT",
}
BAD_PERCENT = re.compile(r"%(?![0-9a-f]{2})|%(?:2f|5c)", re.IGNORECASE)


def markdown_parser():
    """The inert common parser used for rendering and reference discovery."""
    return MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


def logical_media_path(origin, reference):
    """Return a confined normalized path for a logical source-relative reference."""
    if (re.search(r"[\\\x00-\x1f\x7f]", reference) or BAD_PERCENT.search(reference)
            or reference.startswith("/") or "?" in reference or "#" in reference):
        return None
    try:
        parts = urlsplit(reference)
        logical = unquote(parts.path, errors="strict")
    except (ValueError, UnicodeError):
        return None
    if not logical or parts.scheme or parts.netloc or parts.query or parts.fragment:
        return None
    result = list(PurePosixPath(origin).parts[:-1])
    for segment in logical.split("/"):
        if segment == ".":
            continue
        if segment == ".." and result:
            result.pop()
        elif not safe_segment(segment) or segment.casefold() == ".git":
            return None
        else:
            result.append(segment)
    return "/".join(result) if result else None


def image_references(graph):
    parser = markdown_parser()
    refs = set()
    for entry in graph["artifacts"]:
        location = entry["location"]
        body = entry["record"].get("body")
        if not body:
            continue
        for token in parser.parse(body):
            for child in token.children or ():
                if child.type == "image":
                    reference = child.attrGet("src")
                    if reference is not None:
                        path = logical_media_path(location["path"], reference)
                        if path is not None:
                            refs.add((location["source"], path))
    return sorted(refs)


def _complete_container(format_name, raw):
    if format_name == "PNG":
        return raw.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82")
    if format_name == "JPEG":
        return raw.endswith(b"\xff\xd9")
    return len(raw) >= 12 and int.from_bytes(raw[4:8], "little") + 8 == len(raw)


def raster(raw, pixels_remaining):
    """Return type, charged pixels and omission, validating structure and full decode."""
    charged = 0
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(raw), formats=tuple(MEDIA_TYPES)) as image:
                format_name = image.format
                width, height = image.size
                pixels = width * height
                if (max(width, height) > MAX_DIMENSION or pixels > PIXEL_LIMIT
                        or pixels > pixels_remaining):
                    return None, 0, "RESOURCE_LIMIT"
                charged = pixels
                if getattr(image, "n_frames", 1) != 1 or not _complete_container(format_name, raw):
                    return None, charged, "RESOURCE_INVALID"
                image.verify()
        with Image.open(BytesIO(raw), formats=(format_name,)) as image:
            image.load()
    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        return None, charged, "RESOURCE_LIMIT"
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        return None, charged, "RESOURCE_INVALID"
    return MEDIA_TYPES[format_name], charged, None


def _matches(path, prefixes):
    names = path.split("/")
    return any(len(pattern) == len(names) and all(fnmatchcase(name, component)
               for name, component in zip(names, pattern)) for pattern in prefixes)


def collect_resources(root, references, allowlist, classify):
    """Snapshot exact bytes from admitted references and classify their provenance."""
    candidates = patterns(allowlist)
    remaining = TOTAL_MEDIA_LIMIT
    pixels_remaining = TOTAL_PIXELS
    accepted = 0
    resources = []
    for source, path in sorted(set(references)):
        reason = None
        if not _matches(path, candidates):
            reason = "RESOURCE_UNAUTHORIZED"
        elif not all(safe_segment(part) and part.casefold() != ".git" for part in path.split("/")):
            reason = "RESOURCE_UNAUTHORIZED"
        elif accepted >= MEDIA_COUNT_LIMIT or remaining <= 0 or pixels_remaining <= 0:
            reason = "RESOURCE_LIMIT"
        else:
            try:
                raw = read_input(root, path, remaining, file_limit=MEDIA_LIMIT)
            except FileNotFoundError:
                reason = "RESOURCE_MISSING"
            except Problem as exc:
                reason = OMISSION_FROM_READ.get(str(exc))
                if reason is None:
                    raise
            else:
                media_type, charged, reason = raster(raw, pixels_remaining)
                pixels_remaining -= charged
                if reason is None:
                    digest = sha256(raw).hexdigest()
                    classification = classify(source, path, raw, digest)
                    if classification not in {"committed_match", "supplemental", "unknown"}:
                        raise ValueError("Invalid resource provenance")
                    resources.append({
                        "status": "included",
                        "resource": {"source": source, "path": path, "media_type": media_type,
                                     "size": len(raw), "sha256": digest, "provenance": classification},
                        "bytes_base64": b64encode(raw).decode("ascii"),
                    })
                    remaining -= len(raw)
                    accepted += 1
        if reason is not None:
            resources.append({"status": "omitted", "source": source, "path": path, "reason": reason})
    return resources



def collect_project_media(root, graph, allowlist, provenance):
    """Use the admitted graph and exact same-run commit for resource provenance."""
    references = image_references(graph)
    if not references:
        return []
    with committed_media_classifier(root, provenance["commit"]) as classify:
        return collect_resources(root, references, allowlist, classify)

def media_route(record):
    return f'media/{record["sha256"]}.{MEDIA_EXTENSIONS[record["media_type"]]}'


def emit_media(resources, sink):
    """Emit the exact authorized bytes under content-addressed paths."""
    routes = {}
    seen = set()
    emitted = set()
    remaining = TOTAL_MEDIA_LIMIT
    accepted = 0
    for item in resources:
        if item["status"] == "omitted":
            key = item["source"], item["path"]
            target = None, item["reason"]
        else:
            record = item["resource"]
            key = record["source"], record["path"]
            size = record["size"]
            if not 0 < size <= min(remaining, MEDIA_LIMIT) or accepted >= MEDIA_COUNT_LIMIT:
                raise ValueError("Media snapshot exceeds the approved budget")
            encoded = item["bytes_base64"]
            if len(encoded) != 4 * ((size + 2) // 3):
                raise ValueError("Media snapshot size does not match the authorized size")
            raw = b64decode(encoded, validate=True)
            if (len(raw) != size or sha256(raw).hexdigest() != record["sha256"]
                    or b64encode(raw).decode("ascii") != encoded):
                raise ValueError("Media snapshot does not match its authorized digest")
            accepted += 1
            remaining -= size
            path = media_route(record)
            target = path, None
            if path not in emitted:
                sink.write(path, raw)
                emitted.add(path)
        if key in seen:
            raise ValueError("Duplicate logical media reference")
        seen.add(key)
        routes[key] = target
    return routes
