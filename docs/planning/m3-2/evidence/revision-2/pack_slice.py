"""Isolated planning probe: hand Git a dependency-complete slice of a pack."""
import hashlib
import os
from pathlib import Path
import shutil
import stat
import struct
import subprocess
import tempfile
import zlib

GIT = shutil.which("git")
MAX_DATA = 16 << 20
MAX_CHAIN = 64
ENV = {
    "PATH": str(Path(GIT).parent), "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
    "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C",
}


def git(root, *args, data=None, setup=False):
    return subprocess.run([GIT, "-C", str(root), *args], input=data, capture_output=True,
                          env=None if setup else ENV, check=True).stdout


def read_at(stream, offset, length):
    stream.seek(offset)
    data = stream.read(length)
    if len(data) != length:
        raise ValueError("truncated")
    return data


def oid_offset(index, oid, width):
    """Binary search standard index v1 (SHA-1) or v2 fanout ranges."""
    prefix = read_at(index, 0, 8)
    version2 = prefix == b"\xfftOc\0\0\0\x02"
    if not version2 and (prefix.startswith(b"\xfftOc") or width != 20):
        raise ValueError("unrecognized index")
    fanout = 8 if version2 else 0
    stride = width if version2 else width + 4
    first = oid[0]
    lo = int.from_bytes(read_at(index, fanout + 4*(first-1), 4), "big") if first else 0
    hi = int.from_bytes(read_at(index, fanout + 4*first, 4), "big")
    count = int.from_bytes(read_at(index, fanout + 1020, 4), "big")
    names = fanout + 1024
    name_field = 0 if version2 else 4
    if not lo <= hi <= count or names + count*(width+(8 if version2 else 4)) + 2*width > os.fstat(index.fileno()).st_size:
        raise ValueError("invalid index bounds")
    offsets = names + count*(width+4)
    while lo < hi:
        mid = (lo + hi)//2
        name = read_at(index, names + mid*stride + name_field, width)
        if name == oid:
            if not version2:
                return int.from_bytes(read_at(index, names + mid*stride, 4), "big")
            offset = int.from_bytes(read_at(index, offsets + mid*4, 4), "big")
            if offset >> 31:
                position = offsets + count*4 + (offset & 0x7fffffff)*8
                if position + 8 > os.fstat(index.fileno()).st_size - 2*width:
                    raise ValueError("invalid large offset")
                offset = int.from_bytes(read_at(index, position, 8), "big")
            return offset
        if name < oid:
            lo = mid + 1
        else:
            hi = mid
    return None


def offset_encoding(distance):
    if distance <= 0:
        raise ValueError("invalid delta distance")
    result = [distance & 127]
    while distance > 127:
        distance = (distance >> 7) - 1
        result.append((distance & 127) | 128)
    return bytes(reversed(result))


def slice_pack(pack, index, oid, digest):
    """Extract framed compressed records; Git performs delta reconstruction."""
    width = digest().digest_size
    if read_at(pack, 0, 8) not in (b"PACK\0\0\0\x02", b"PACK\0\0\0\x03"):
        raise ValueError("invalid pack")
    end = os.fstat(pack.fileno()).st_size - width
    if read_at(pack, end, width) != read_at(index, os.fstat(index.fileno()).st_size-2*width, width):
        raise ValueError("pack/index mismatch")
    offset = oid_offset(index, oid, width)
    if offset is None:
        return None, 0, 0
    pending = []
    remaining = MAX_DATA
    while True:
        if not 12 <= offset < end or len(pending) >= MAX_CHAIN:
            raise ValueError("invalid offset or chain limit")
        pack.seek(offset)
        header = bytearray(pack.read(1))
        kind = (header[0] >> 4) & 7
        size = header[0] & 15
        shift = 4
        while header[-1] & 128:
            if shift > 60:
                raise ValueError("invalid object size")
            header.extend(read_at(pack, pack.tell(), 1))
            size |= (header[-1] & 127) << shift
            shift += 7
        if size > remaining:
            raise ValueError("inflated frame limit")
        remaining -= size
        base = None
        ref = b""
        if kind == 6:
            value = read_at(pack, pack.tell(), 1)[0]
            distance = value & 127
            while value & 128:
                if distance > end:
                    raise ValueError("invalid delta offset")
                value = read_at(pack, pack.tell(), 1)[0]
                distance = ((distance+1) << 7) | (value & 127)
            if distance == 0:
                raise ValueError("zero delta distance")
            base = offset - distance
        elif kind == 7:
            ref = read_at(pack, pack.tell(), width)
            base = oid_offset(index, ref, width)
            if base is None or any(item[0] == base for item in pending) or base == offset:
                raise ValueError("missing or cyclic delta base")
        elif kind not in (1, 2, 3, 4):
            raise ValueError("invalid pack entry type")
        frame = bytearray()
        inflater = zlib.decompressobj()
        inflated = 0
        while not inflater.eof:
            allowance = min(4096, end-pack.tell(), MAX_DATA-len(frame))
            if allowance <= 0:
                raise ValueError("compressed frame limit")
            chunk = pack.read(allowance)
            if not chunk:
                raise ValueError("truncated frame")
            # Inflate only to locate the compressed frame and enforce its size.
            # Git independently verifies content and applies delta instructions.
            inflated += len(inflater.decompress(chunk, size-inflated+1))
            if inflated > size or inflater.unconsumed_tail:
                raise ValueError("invalid inflated size")
            consumed = len(chunk)-len(inflater.unused_data)
            frame.extend(chunk[:consumed])
        if size != inflated:
            raise ValueError("invalid inflated length")
        pending.append((offset, header, kind, base, ref, frame))
        if base is None:
            break
        offset = base

    result = bytearray(b"PACK\0\0\0\x02" + struct.pack(">I", len(pending)))
    positions = {}
    for original, header, kind, base, ref, frame in reversed(pending):
        positions[original] = len(result)
        result.extend(header)
        if kind == 6:
            result.extend(offset_encoding(positions[original]-positions[base]))
        else:
            result.extend(ref)
        result.extend(frame)
    result.extend(digest(result).digest())
    return bytes(result), len(pending), MAX_DATA-remaining


def open_regular(path, parent):
    child = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    if not stat.S_ISREG(os.fstat(child).st_mode):
        os.close(child)
        raise ValueError("expected regular file")
    return os.fdopen(child, "rb")


def check(fmt, base, use_offset, index_version=2):
    digest = hashlib.sha1 if fmt == "sha1" else hashlib.sha256
    source = base / "source"
    clean = base / "scratch"
    source.mkdir()
    clean.mkdir()
    for path in (source, clean):
        git(path, "init", "-q", "--object-format="+fmt, setup=True)
    records = []
    pairs = b"".join(hashlib.sha256(str(i).encode()).hexdigest().encode()+b"\n" for i in range(4096))
    for i in range(36):
        payload = pairs[:130000] + str(i).encode() + pairs[130000:]
        oid = git(source, "hash-object", "-w", "--stdin", data=payload, setup=True).strip()
        records.append((oid, payload))
    unrelated = []
    for i in range(32):
        payload = hashlib.shake_256(f"unrelated-{i}".encode()).digest(32000)
        unrelated.append(git(source, "hash-object", "-w", "--stdin", data=payload, setup=True).strip())
    options = [f"--index-version={index_version}"]
    if use_offset:
        options.append("--delta-base-offset")
    directory = source/".git/objects/pack"
    git(source, "pack-objects", "--window=20", "--depth=10", *options, str(directory/"pack"),
        data=b"\n".join([oid for oid, _ in records] + unrelated)+b"\n", setup=True)
    git(source, "prune-packed", setup=True)
    pack_path = next(directory.glob("*.pack"))
    idx_path = pack_path.with_suffix(".idx")
    pack_path.with_suffix(".promisor").touch()
    objects = source/".git/objects"
    alternates = objects/"info/alternates"
    alternates.write_text("/inert/untrusted/store\n")
    git(source, "config", "remote.origin.promisor", "true", setup=True)
    git(source, "config", "remote.origin.url", "ext::false", setup=True)
    parent = os.open(directory, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with open_regular(pack_path.name, parent) as pack, open_regular(idx_path.name, parent) as index:
            missing = slice_pack(pack, index, bytes(digest().digest_size), digest)
            assert missing == (None, 0, 0)
            for name, payload in reversed(records):
                selected, entries, inflated = slice_pack(pack, index, bytes.fromhex(name.decode()), digest)
                if entries > 1:
                    break
            assert entries > 1
            assert len(selected) < pack_path.stat().st_size // 2
            git(clean, "index-pack", "--stdin", data=selected)
            assert git(clean, "cat-file", "blob", name.decode()) == payload
            assert alternates.read_text() == "/inert/untrusted/store\n"
            print(fmt, f"idx-v{index_version}", "OFS" if use_offset else "REF", "source_pack", pack_path.stat().st_size,
                  "source_index", idx_path.stat().st_size, "slice", len(selected), "entries", entries,
                  "inflated_frames", inflated, "blob", len(payload), "oid", name.decode(), flush=True)
        unsafe = directory/"unsafe.pack"
        unsafe.symlink_to(pack_path)
        try:
            open_regular(unsafe.name, parent)
        except OSError:
            pass
        else:
            raise AssertionError("accepted symlink")
    finally:
        os.close(parent)


def loose_control(base):
    source, clean = base / "source", base / "scratch"
    for path in (source, clean):
        path.mkdir()
        git(path, "init", "-q", setup=True)
    payload = b"bounded loose fixture"
    oid = git(source, "hash-object", "-w", "--stdin", data=payload, setup=True).decode().strip()
    prefix = Path(".git") / "objects" / oid[:2]
    parent = os.open(source / prefix, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with open_regular(oid[2:], parent) as stream:
            compressed = stream.read(1025)
            assert len(compressed) <= 1024
        decoder = zlib.decompressobj()
        framed = decoder.decompress(compressed, 1024)
        assert decoder.eof and not decoder.unused_data
        assert framed == b"blob 21\0" + payload
        assert hashlib.sha1(framed).hexdigest() == oid
        (clean / prefix).mkdir()
        (clean / prefix / oid[2:]).write_bytes(compressed)
        assert git(clean, "cat-file", "blob", oid) == payload
        (source / prefix / oid[2:]).unlink()
        try:
            open_regular(oid[2:], parent)
        except FileNotFoundError:
            pass
        else:
            raise AssertionError("missing loose object was found")
        print("loose sha1 verified exact blob and digest; missing local source object detected")
    finally:
        os.close(parent)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-pack-slice-") as directory:
        for i, (fmt, use_offset, idx) in enumerate((("sha1", True, 2), ("sha1", False, 2), ("sha256", True, 2), ("sha1", False, 1))):
            base = Path(directory)/str(i)
            base.mkdir()
            check(fmt, base, use_offset, idx)
        base = Path(directory) / "loose"
        base.mkdir()
        loose_control(base)
