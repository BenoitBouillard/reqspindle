"""Linux planning probe. Source admission, dependency slicing, and integrated readback."""
from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
from pathlib import Path
import os
import resource
import shutil
import stat
import struct
import subprocess
import tempfile
import time
import zlib

from reqspindle.configuration import CommonConfiguration, resolve_engineering
from reqspindle.filesystem import open_directory
from reqspindle.parsing import parse

GIT = shutil.which("git")
ENV = {
    "PATH": str(Path(GIT).parent), "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
    "GIT_ALLOW_PROTOCOL": "", "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C",
}
DIGEST = hashlib.sha1
WIDTH = DIGEST().digest_size
LIMIT = 16 << 20


class Refusal(Exception):
    pass


def require(condition, code="GIT_INSPECTION_FAILED"):
    if not condition:
        raise Refusal(code)


def git(root, *args, data=None, setup=False):
    return subprocess.run([GIT, "-C", str(root), *args], input=data, capture_output=True,
                          env=None if setup else ENV, check=True).stdout


def identity(kind, data):
    return DIGEST(kind + b" " + str(len(data)).encode() + b"\0" + data).digest()


def ge(value, width=4):
    return value.to_bytes(width, "big")


def integer(data):
    return int.from_bytes(data, "big")


def read_at(stream, offset, length):
    require(offset >= 0)
    stream.seek(offset)
    data = stream.read(length)
    require(len(data) == length)
    return data


def pack_header(kind, length):
    result = bytearray([(kind << 4) | (length & 15)])
    length >>= 4
    while length:
        result[-1] |= 128
        result.append(length & 127)
        length >>= 7
    return bytes(result)


def varint(number):
    data = bytearray()
    while number >= 128:
        data.append((number & 127) | 128)
        number >>= 7
    return bytes(data) + bytes([number])


def read_varint(data, start=0):
    value = 0
    for i in range(10):
        require(start+i < len(data))
        part = data[start+i]
        require(i < 9 or part <= 1)
        value |= (part & 127) << (7*i)
        if part < 128:
            require(i == 0 or part != 0)
            return value, start+i+1
    raise Refusal("GIT_INSPECTION_FAILED")


def frame(kind, payload, base=b""):
    return pack_header(kind, len(payload)) + base + zlib.compress(payload)


def pack_bytes(frames):
    body = b"PACK" + ge(2) + ge(len(frames)) + b"".join(frames)
    return body + DIGEST(body).digest()


def header(stream, start, end):
    first = read_at(stream, start, 1)[0]
    kind, length, part, shift = (first >> 4) & 7, first & 15, first, 4
    position = start+1
    while part & 128:
        require(position < end and shift <= 60)
        part = read_at(stream, position, 1)[0]
        length |= (part & 127) << shift
        shift += 7
        position += 1
    return kind, length, position


@dataclass
class Entry:
    oid: bytes
    size: int
    wire: bytes


class Ledger:
    def __init__(self, *, work=LIMIT, frames=64, wire=LIMIT, metadata=64 << 20):
        self.admitted = {"frame_work_bytes": 0, "packed_chain_frames": 0,
                         "slice_bytes": 12+WIDTH, "metadata_bytes": 0}
        self.limits = dict(zip(self.admitted, (work, frames, wire, metadata)))
        self.commands = 0
        self.compressed_reads = 0

    def add(self, name, count):
        require(self.admitted[name]+count <= self.limits[name], "LIMIT_EXCEEDED:"+name)
        self.admitted[name] += count


class Pack:
    def __init__(self, directory, name, stack, ledger):
        self.name = name
        self.stream, pack_stat = stack.enter_context(directory.file(name+".pack"))
        index, idx_stat = stack.enter_context(directory.file(name+".idx"))
        ledger.add("metadata_bytes", 12+WIDTH+idx_stat.st_size)
        self.end = pack_stat.st_size-WIDTH
        descriptor = read_at(self.stream, 0, 12)
        require(descriptor[:8] in (b"PACK\0\0\0\x02", b"PACK\0\0\0\x03"))
        raw = read_at(index, 0, idx_stat.st_size)
        require(len(raw) >= 1032+2*WIDTH and raw[:8] == b"\xfftOc\0\0\0\x02")
        require(DIGEST(raw[:-WIDTH]).digest() == raw[-WIDTH:])
        require(read_at(self.stream, self.end, WIDTH) == raw[-2*WIDTH:-WIDTH])
        fanout = struct.unpack(">256I", raw[8:1032])
        count = fanout[-1]
        require(count == integer(descriptor[8:]))
        oid_end = 1032+WIDTH*count
        table = oid_end+4*count
        large_start = table+4*count
        require(large_start+2*WIDTH <= len(raw))
        large = raw[large_start:-2*WIDTH]
        require(len(large) % 8 == 0)
        self.by_oid = {}
        self.by_offset = {}
        self.crc = {}
        used_large = set()
        observed = [0]*256
        prior = b""
        for i in range(count):
            oid = raw[1032+i*WIDTH:1032+(i+1)*WIDTH]
            require(oid > prior)
            prior = oid
            observed[oid[0]] += 1
            offset = integer(raw[table+4*i:table+4*(i+1)])
            if offset >> 31:
                slot = offset & 0x7fffffff
                require(slot*8 < len(large) and slot not in used_large)
                used_large.add(slot)
                offset = integer(large[8*slot:8*(slot+1)])
            require(12 <= offset < self.end and offset not in self.by_offset)
            self.by_oid[oid] = offset
            self.by_offset[offset] = oid
            self.crc[offset] = integer(raw[oid_end+4*i:oid_end+4*(i+1)])
        require(len(used_large)*8 == len(large))
        for i in range(1, 256):
            observed[i] += observed[i-1]
        require(tuple(observed) == fanout)
        ordered = sorted(self.by_offset)
        require((ordered[0] if ordered else self.end) == 12)
        self.next_offset = dict(zip(ordered, ordered[1:]+[self.end]))


class Store:
    def __init__(self, root, stack, meta, *, limits=None):
        self.meta = meta
        self.limits = limits or {}
        self.obj = stack.enter_context(root.directory(".git")).directory("objects")
        self.obj = stack.enter_context(self.obj)
        if self.obj.contains("info"):
            with self.obj.directory("info") as info:
                require(not any(info.contains(x) for x in ("alternates", "http-alternates")), "GIT_UNSAFE")
        self.packs = []
        if self.obj.contains("pack"):
            directory = stack.enter_context(self.obj.directory("pack"))
            names = sorted(directory.names())
            prefixes = [name[:-4] for name in names if name.endswith(".idx")]
            require(set(prefixes) == {name[:-5] for name in names if name.endswith(".pack")})
            for prefix in prefixes:
                self.packs.append(Pack(directory, prefix, stack, meta))
        self.verified = 0
        self.peak_work = 0
        self.peak_slice = 0
        self.peak_frames = 0

    def find(self, oid):
        name = oid.hex()
        if self.obj.contains(name[:2]):
            with self.obj.directory(name[:2]) as directory:
                if directory.contains(name[2:]):
                    with directory.file(name[2:]) as (stream, info):
                        require(info.st_size <= LIMIT, "LIMIT_EXCEEDED:loose")
                        return stream.read(info.st_size+1), None
        for pack in self.packs:
            if oid in pack.by_oid:
                return pack, pack.by_oid[oid]
        raise Refusal("REQUIRED_OBJECT_MISSING")

    def get(self, oid, scratch, *, expected_kind=b"blob"):
        ledger = Ledger(**self.limits)
        entries = {}
        active = set()

        def resolve(key, pack=None, offset=None):
            require(key not in active)
            if key in entries:
                return entries[key]
            ledger.add("packed_chain_frames", 1)
            active.add(key)
            source, offset = self.find(key) if pack is None else (pack, offset)
            if offset is None:
                ledger.compressed_reads += len(source)
                inflater = zlib.decompressobj()
                raw = inflater.decompress(source, LIMIT+1)
                require(len(raw) <= LIMIT, "LIMIT_EXCEEDED:loose")
                require(inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail)
                label, sep, payload = raw.partition(b"\0")
                kind, length = label.split(b" ", 1)
                require(sep and length == str(len(payload)).encode() and identity(kind, payload) == key)
                kind_number = {b"commit": 1, b"tree": 2, b"blob": 3, b"tag": 4}[kind]
                ledger.add("frame_work_bytes", len(raw)+len(payload))
                wire = frame(kind_number, payload)
                size = len(payload)
            else:
                end = source.next_offset[offset]
                kind, length, position = header(source.stream, offset, end)
                require(position <= end and kind in (1, 2, 3, 4, 6, 7))
                ledger.add("frame_work_bytes", length)
                ledger.compressed_reads += end-offset
                require(end-offset <= LIMIT, "LIMIT_EXCEEDED:compressed")
                entry_wire = read_at(source.stream, offset, end-offset)
                require(zlib.crc32(entry_wire) == source.crc[offset])
                if kind == 6:
                    cursor = position-offset
                    part = entry_wire[cursor]
                    distance = part & 127
                    cursor += 1
                    while part & 128:
                        require(cursor < len(entry_wire) and distance <= offset)
                        part = entry_wire[cursor]
                        distance = ((distance+1) << 7) + (part & 127)
                        cursor += 1
                    base_offset = offset-distance
                    require(12 <= base_offset < offset and base_offset in source.by_offset)
                    base_key = source.by_offset[base_offset]
                elif kind == 7:
                    cursor = position-offset+WIDTH
                    require(cursor < len(entry_wire))
                    base_key = entry_wire[cursor-WIDTH:cursor]
                else:
                    cursor = position-offset
                compressed = entry_wire[cursor:]
                inflater = zlib.decompressobj()
                decoded = inflater.decompress(compressed, length+1)
                require(inflater.eof and not inflater.unused_data and len(decoded) == length)
                if kind in (6, 7):
                    base_size, position = read_varint(decoded)
                    size, position = read_varint(decoded, position)
                    require(position < len(decoded))
                    ledger.add("frame_work_bytes", size)
                    base = (resolve(base_key, source, base_offset) if kind == 6
                            else resolve(base_key))
                    require(base.size == base_size)
                    wire = pack_header(7, length)+base.oid+compressed
                else:
                    size = length
                    ledger.add("frame_work_bytes", size)
                    wire = entry_wire
            ledger.add("slice_bytes", len(wire))
            item = Entry(key, size, wire)
            entries[key] = item
            active.remove(key)
            return item

        try:
            resolve(oid)
        except (OSError, ValueError, IndexError, KeyError, zlib.error) as error:
            raise Refusal("GIT_INSPECTION_FAILED") from error
        data = pack_bytes([entry.wire for entry in entries.values()])
        require(len(data) == ledger.admitted["slice_bytes"])
        git(scratch, "-c", "pack.threads=1", "index-pack", "--stdin", data=data)
        ledger.commands += 1
        exact = git(scratch, "cat-file", expected_kind.decode(), oid.hex())
        ledger.commands += 1
        require(len(exact) == entries[oid].size and identity(expected_kind, exact) == oid)
        self.verified += 1
        self.peak_work = max(self.peak_work, ledger.admitted["frame_work_bytes"])
        self.peak_slice = max(self.peak_slice, len(data))
        self.peak_frames = max(self.peak_frames, len(entries))
        self.meta.compressed_reads += ledger.compressed_reads
        self.meta.commands += ledger.commands
        for path in (scratch/".git/objects/pack").iterdir():
            path.unlink()
        return exact


def open_store(repo, scratch, stack, *, limits=None):
    scratch.mkdir(exist_ok=True)
    git(scratch, "init", "-q")
    root = stack.enter_context(open_directory(repo))
    meta = Ledger()
    return Store(root, stack, meta, limits=limits)


def synthetic_pack(repo, stem, entries, *, unsorted=False):
    dest = repo/".git/objects/pack"
    dest.mkdir(exist_ok=True)
    wire = pack_bytes([wire for _, wire in entries])
    rows = []
    offset = 12
    for oid, data in entries:
        rows.append((oid, zlib.crc32(data), offset))
        offset += len(data)
    rows.sort()
    fanout = [0]*256
    for oid, _, _ in rows:
        fanout[oid[0]] += 1
    for i in range(1, 256):
        fanout[i] += fanout[i-1]
    if unsorted:
        rows.reverse()
    index = (b"\xfftOc\0\0\0\x02" + b"".join(map(ge, fanout))
             + b"".join(row[0] for row in rows) + b"".join(ge(row[1]) for row in rows)
             + b"".join(ge(row[2]) for row in rows) + wire[-WIDTH:])
    (dest/(stem+".pack")).write_bytes(wire)
    (dest/(stem+".idx")).write_bytes(index+DIGEST(index).digest())


def scenario(base):
    repo, scratch = base/"source", base/"scratch"
    repo.mkdir()
    git(repo, "init", "-q")
    # 3 MiB result reconstructed from <=64 KiB copies, encoded by a tiny delta stream.
    data = b"ABCD"*16384
    base_oid = identity(b"blob", data)
    (repo/".git/objects"/base_oid.hex()[:2]).mkdir()
    loose = repo/".git/objects"/base_oid.hex()[:2]/base_oid.hex()[2:]
    loose.write_bytes(zlib.compress(b"blob 65536\0"+data))
    mid = data*48
    mid_oid = identity(b"blob", mid)
    delta = varint(len(data))+varint(len(mid))+bytes([128])*48
    synthetic_pack(repo, "pack-a", [(mid_oid, frame(7, delta, base_oid))])
    end = mid+b"x"
    end_oid = identity(b"blob", end)
    # Copy from reconstructed mid then append x.
    top_delta = varint(len(mid))+varint(len(end))+bytes([192, 48, 1, ord("x")])
    synthetic_pack(repo, "pack-b", [(end_oid, frame(7, top_delta, mid_oid))])
    # A legitimate duplicate of the middle object, later lexical order.
    synthetic_pack(repo, "pack-c", [(mid_oid, frame(3, mid))])

    def check(code, function, **limits):
        with ExitStack() as stack:
            store = open_store(repo, scratch, stack, limits=limits)
            try:
                function(store)
            except Refusal as fault:
                assert str(fault) == code, (str(fault),code)
                assert store.meta.commands == 0
                print("refused", code, "before child")
            else:
                raise AssertionError(code)

    with ExitStack() as stack:
        store = open_store(repo, scratch, stack)
        assert store.get(end_oid, scratch) == end
        assert store.peak_frames == 3
        print("cross-pack REF + loose + duplicate", "frames", store.peak_frames, "slice",
              store.peak_slice, "work", store.peak_work, "blob", len(end))
        exact = store.peak_work
        wire = store.peak_slice
    with ExitStack() as stack:
        store = open_store(repo, scratch, stack, limits={"work":exact,"wire":wire,"frames":3})
        assert store.get(end_oid, scratch) == end
        print("exact frame/work/slice limits admitted")
    check("LIMIT_EXCEEDED:frame_work_bytes", lambda store: store.get(end_oid,scratch), work=exact-1)
    check("LIMIT_EXCEEDED:slice_bytes", lambda store: store.get(end_oid,scratch), wire=wire-1)
    check("LIMIT_EXCEEDED:packed_chain_frames", lambda store: store.get(end_oid,scratch), frames=2)
    loose.unlink()
    check("REQUIRED_OBJECT_MISSING", lambda store: store.get(end_oid,scratch))
    # The later pack has a valid independent copy, but resolution refuses the
    # unavailable base of the deterministically chosen physical representation.
    synthetic_pack(repo,"pack-b",[(end_oid,frame(7,top_delta,mid_oid))])
    alias = identity(b"blob", b"cycle fixture")
    synthetic_pack(repo,"pack-a",[(mid_oid,frame(7,varint(len(mid))+varint(len(mid))+b"\xc0\x30",alias))])
    synthetic_pack(repo,"pack-e",[(alias,frame(7,varint(len(mid))+varint(len(mid))+b"\xc0\x30",mid_oid))])
    check("GIT_INSPECTION_FAILED", lambda store: store.get(end_oid,scratch))
    for suffix in (".idx",".pack"):
        (repo/".git/objects/pack"/("pack-e"+suffix)).unlink()
    synthetic_pack(repo, "pack-a", [(mid_oid, frame(7, delta, base_oid))])
    # A malformed requested representation is refused without fallback.
    malformed = b"\x80"*12
    synthetic_pack(repo,"pack-b",[(end_oid,frame(7,malformed,mid_oid))])
    check("GIT_INSPECTION_FAILED", lambda store: store.get(end_oid,scratch))
    synthetic_pack(repo,"pack-b",[(end_oid,frame(7,varint(len(mid))+varint(1<<32)+b"\x80",mid_oid))])
    check("LIMIT_EXCEEDED:frame_work_bytes", lambda store: store.get(end_oid,scratch))
    synthetic_pack(repo,"pack-b",[(end_oid,frame(7,top_delta,mid_oid))])
    synthetic_pack(repo,"pack-d",[(base_oid,frame(3,data)),(end_oid,frame(3,end))],unsorted=True)
    try:
        with ExitStack() as stack:
            open_store(repo,scratch,stack)
    except Refusal as fault:
        assert str(fault) == "GIT_INSPECTION_FAILED"
        print("checksum-valid malformed object-name order refused before lookup")
    else:
        raise AssertionError("malformed index accepted")
    for suffix in (".idx",".pack"):
        (repo/".git/objects/pack"/("pack-d"+suffix)).unlink()
    alternates = repo/".git/objects/info/alternates"
    alternates.write_text("/inert/alternate/store\n")
    try:
        with ExitStack() as stack:
            open_store(repo,scratch,stack)
    except Refusal as fault:
        assert str(fault) == "GIT_UNSAFE"
        print("alternates refused at source admission")
    else:
        raise AssertionError("alternates admitted")
    alternates.unlink()
    objects = repo/".git/objects"
    sibling = repo/".git/objects-old"
    objects.rename(sibling)
    objects.symlink_to(sibling, target_is_directory=True)
    try:
        with ExitStack() as stack:
            open_store(repo,scratch,stack)
    except Exception as fault:
        assert str(fault) == "PATH_UNSAFE"
        print("redirected objects ancestor refused by confined directory gate")
    else:
        raise AssertionError("redirected ancestor admitted")


def deep_chain(base):
    repo, scratch = base/"deep", base/"scratch"
    repo.mkdir()
    git(repo, "init", "-q")
    payload = b"x"
    oid = identity(b"blob", payload)
    frames = [(oid, frame(3, payload))]
    for _ in range(23):
        new = payload+b"x"
        target = identity(b"blob", new)
        delta = varint(len(payload))+varint(len(new))+bytes([144,len(payload),1,ord("x")])
        frames.append((target,frame(7,delta,oid)))
        oid, payload = target,new
    synthetic_pack(repo,"pack-long",frames)
    with ExitStack() as stack:
        store = open_store(repo,scratch,stack,limits={"frames":24})
        assert store.get(oid,scratch) == payload and store.peak_frames == 24
        print("24-frame dependency chain admitted", "slice",store.peak_slice,"work",store.peak_work)
    with ExitStack() as stack:
        store = open_store(repo,scratch,stack,limits={"frames":23})
        try:
            store.get(oid,scratch)
        except Refusal as fault:
            assert str(fault) == "LIMIT_EXCEEDED:packed_chain_frames" and store.meta.commands == 0
            print("24-frame dependency chain refused under 23-frame cap before child")
        else:
            raise AssertionError("admitted excessive dependency chain")


def integrated(base):
    repo, scratch = base/"real", base/"scratch"
    repo.mkdir()
    git(repo,"init","-q")
    cfg = b"config_version: '0.1'\nproject: Packed\nsources:\n  - key: project\n    path: .\n    namespaces: [PACK]\n    include: [records/*.yaml, records/*.md]\n"
    (repo/"reqspindle.yaml").write_bytes(cfg)
    records = repo/"records"
    records.mkdir()
    expected = 0
    for i in range(32):
        md = i % 4 == 0
        lines = ["schema_version: '0.1'","artifacts:"]
        for j in range(1 if md else 80):
            expected += 1
            lines += [f"  - id: PACK-REQ-{expected:03d}", "    type: requirement",
                      f"    title: 'Snapshot reading {i}/{j}'", "    status: draft",
                      "    description: 'Record the available instrument value and operating mode.'"]
        body = "\n".join(lines)+"\n"
        if md:
            body = "---\n"+body+"---\n\nDocument units and conditions.\n"
        (records/f"part-{i:02d}.{ 'md' if md else 'yaml'}").write_text(body)
    git(repo,"add",".")
    global ENV
    existing = ENV
    ENV = dict(ENV, GIT_AUTHOR_DATE="2026-12-12T12:00:00Z",
               GIT_COMMITTER_DATE="2026-12-12T12:00:00Z")
    try:
        git(repo,"-c","user.name=Probe","-c","user.email=probe@example.invalid","commit","-qm","fixture")
    finally:
        ENV = existing
    head = bytes.fromhex(git(repo,"rev-parse","HEAD").decode().strip())
    git(repo,"repack","-adq")
    git(repo,"prune-packed")
    def tree_rows(raw):
        pos = 0
        result = {}
        while pos < len(raw):
            end = raw.index(b"\0",pos)
            kind,path = raw[pos:end].split(b" ",1)
            result[path] = (kind,raw[end+1:end+1+WIDTH])
            pos = end+1+WIDTH
        return result
    started = time.perf_counter()
    with ExitStack() as stack:
        store = open_store(repo,scratch,stack)
        commit = store.get(head,scratch,expected_kind=b"commit")
        tree = bytes.fromhex(commit.splitlines()[0].split()[1].decode())
        root = tree_rows(store.get(tree,scratch,expected_kind=b"tree"))
        config_blob = store.get(root[b"reqspindle.yaml"][1],scratch)
        parsed = parse(config_blob)
        config = resolve_engineering(CommonConfiguration("0.1",parsed,len(config_blob)))
        assert config.includes == [["records","*.yaml"],["records","*.md"]]
        files = tree_rows(store.get(root[b"records"][1],scratch,expected_kind=b"tree"))
        maximum = file_bytes = count = 0
        for path,(mode,oid) in sorted(files.items()):
            assert mode == b"100644" and path.endswith((b".yaml",b".md"))
            payload = store.get(oid,scratch)
            file_bytes += len(payload)
            for record in parse(payload, markdown=path.endswith(b".md"))["artifacts"]:
                maximum = max(maximum,int(record["id"].rsplit("-",1)[1]))
                count += 1
        assert maximum == count == expected
        print("packed selected snapshot", head.hex(), "files",len(files), "declarations",count,
              "bytes",file_bytes,"max",maximum,"verified_objects",store.verified,
              "metadata",store.meta.admitted["metadata_bytes"],"compressed_reads",store.meta.compressed_reads,
              "git_children",store.meta.commands,"peak_slice",store.peak_slice,
              "peak_chain",store.peak_frames,"peak_frame_work",store.peak_work,
              "seconds",round(time.perf_counter()-started,4),
              "parent_peak_kib",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              "child_high_water_kib",resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-closure-") as name:
        base = Path(name)
        scenario(base)
        deep_chain(base)
        integrated(base)
