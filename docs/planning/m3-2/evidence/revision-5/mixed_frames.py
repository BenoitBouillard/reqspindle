"""F56 planning seam: preserve the selected physical chain in a scratch pack."""
from contextlib import ExitStack
from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys
import tempfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "revision-4"))
from catalog import Accounting, Refusal, digest_oid, git, measured_git, observed, require
from backend import frame, ge, pack_bytes, pack_header, synthetic_pack

MIB = 1 << 20


@dataclass
class Work(Accounting):
    work_limit: int = 512 * MIB
    frame_limit: int = 16 * MIB

    def charge_work(self, phase, amount):
        if phase != "compressed":
            upcoming = amount if phase == "inflated" else amount // 2
            require(self.inflated + self.reconstructed // 2 + upcoming <= self.frame_limit,
                    "LIMIT_EXCEEDED:frame_work_bytes")
        self.admit("packed_work", amount, self.work_limit)
        setattr(self, phase, getattr(self, phase) + amount)


def ofs(distance):
    assert distance > 0
    encoded = [distance & 127]
    while distance >= 128:
        distance = (distance >> 7) - 1
        encoded.append(128 | (distance & 127))
    return bytes(reversed(encoded))


def select(catalogs, oid, ledger, chain_limit, frame_work_limit):
    def lookup(oid):
        ledger.admit("requests", 1, 100_000)
        for catalog in catalogs:
            try:
                return catalog, catalog.row(oid)
            except Refusal as fault:
                if str(fault) != "REQUIRED_OBJECT_MISSING":
                    raise
        raise Refusal("REQUIRED_OBJECT_MISSING")

    catalog, row = lookup(oid)
    active = set()
    chain = []
    infl_recon = 0
    while True:
        locator = (catalog.observed[:4], catalog.offset_table[row])
        require(locator not in active)
        require(len(chain) < chain_limit, "LIMIT_EXCEEDED:packed_chain_frames")
        active.add(locator)
        kind, length, compressed, base, size, base_size = catalog.read(row)
        infl_recon += length + size
        require(infl_recon <= frame_work_limit, "LIMIT_EXCEEDED:frame_work_bytes")
        if chain:
            require(chain[-1][-1] == size)
        chain.append((locator, catalog.oid(row), kind, length, compressed, size, base_size))
        if base is None:
            return list(reversed(chain)), infl_recon
        if kind == 6:
            row = base
        else:
            assert kind == 7
            catalog, row = lookup(base)


def construct(chain, cap):
    # Compute exact wire size and each translated offset before assembling.
    parts = []
    expected = {}
    position = 12
    prior = None
    for locator, oid, kind, length, compressed, _, _ in chain:
        if prior is None:
            prefix = pack_header(kind, length)
        else:
            prefix = pack_header(6, length) + ofs(position - prior)
        expected[position] = oid.hex()
        prior = position
        position += len(prefix) + len(compressed)
        require(position + 20 <= cap, "LIMIT_EXCEEDED:slice_bytes")
        parts.extend((prefix, compressed))
    return parts, expected


def reconstruct(source, scratch, oid, ledger, *, chain_cap=64, frame_cap=16*MIB, slice_cap=16*MIB):
    ledger.frame_limit = frame_cap
    with ExitStack() as stack:
        catalogs = observed(source, ledger, stack, "sha1")
        chain, frame_used = select(catalogs, oid, ledger, chain_cap, frame_cap)
    parts, expected = construct(chain, slice_cap)
    body = b"PACK" + ge(2) + ge(len(chain)) + b"".join(parts)
    wire = body + hashlib.sha1(body).digest()
    ledger.admit("scratch", len(wire), slice_cap)
    scratch.mkdir()
    measured_git(ledger, scratch, "init", "-q")
    packed = measured_git(ledger, scratch, "-c", "pack.threads=1", "index-pack", "--stdin", data=wire)
    index_name = packed.strip().split()[1].decode() + ".idx"
    index = scratch / ".git" / "objects" / "pack" / ("pack-" + index_name)
    index_size = index.stat().st_size
    ledger.metadata_read(index_size)
    # Git computed an ID for each scratch frame. Compare by offset, so a
    # corrupt physical base cannot hide behind an equal-OID entry elsewhere.
    raw_index = index.read_bytes()
    require(len(raw_index) == index_size)
    rows = measured_git(ledger, scratch, "show-index", data=raw_index, output_limit=80*len(chain)).splitlines()
    actual = {int(fields[0]): fields[1].decode() for fields in map(bytes.split, rows)}
    require(len(rows) == len(expected) and actual == expected)
    output = measured_git(ledger, scratch, "cat-file", "blob", oid.hex(), output_limit=chain[-1][-2])
    require(len(output) == chain[-1][-2] and digest_oid("sha1", output) == oid)
    ledger.admit("delivered",len(output),512*MIB)
    return output, chain, frame_used


A, B, C = b"object A", b"object B", b"object C"
A_ID, B_ID, C_ID = (digest_oid("sha1", value) for value in (A, B, C))


def insert_delta(result):
    # All fixture objects have the same size. This literal delta also makes
    # the tampered-base test independent of the final result's hash check.
    return bytes((len(A), len(result), len(result))) + result


def install(source, *frames):
    wire = pack_bytes(frames)
    git(source, "index-pack", "--stdin", data=wire)
    return wire[-20:].hex()


def seed(source):
    source.mkdir()
    git(source, "init", "-q")
    a1 = frame(3, A)
    b2 = frame(3, B)
    a2 = frame(7, insert_delta(A), B_ID)
    c2 = frame(6, insert_delta(C), ofs(len(a2)))
    first = install(source, a1, frame(6, insert_delta(B), ofs(len(a1))))
    second = install(source, b2, a2, c2, frame(3, b"unrelated 0"))
    assert first < second
    for oid in (first, second):
        idx = source / ".git" / "objects" / "pack" / ("pack-" + oid + ".idx")
        git(source, "verify-pack", "-v", str(idx))
    assert git(source, "cat-file", "blob", C_ID.hex()) == C
    print("Ordinary source packs verified by Git:", first, second)
    return first, second


def must_refuse(root, repo, label, expected, *, expected_calls=0, **caps):
    ledger = Work(work_limit=caps.pop("work_cap",512*MIB))
    try:
        reconstruct(repo, root / label, C_ID, ledger, **caps)
    except Refusal as fault:
        assert str(fault) == expected, str(fault)
        assert ledger.child_calls == expected_calls
        print(label, str(fault), "scratch_children", ledger.child_calls)
    else:
        raise AssertionError("Unexpected success: " + label)


def cycle_fixture(repo):
    repo.mkdir()
    git(repo, "init", "-q")
    # Index claims are synthetic because Git cannot index a real cycle.
    synthetic_pack(repo,"pack-a",[(C_ID,frame(7,insert_delta(C),B_ID))])
    synthetic_pack(repo,"pack-b",[(B_ID,frame(7,insert_delta(B),C_ID))])


def main(root):
    source = root / "source"
    first, second = seed(source)
    measured = Work()
    value, chain, frame_used = reconstruct(source, root / "intact", C_ID, measured)
    assert value == C
    assert [entry[1] for entry in chain] == [A_ID,B_ID,A_ID,C_ID]
    assert chain[0][0] != chain[2][0]
    assert [entry[2] for entry in chain] == [3,6,7,6]
    print("Physical base-first chain A1/B1/A2/C2:", [node[0][1] for node in chain])
    print("C bytes", value.hex(), "OID", C_ID.hex(), "scratch bytes", measured.scratch,
          "packed work", measured.packed_work, "frame work", frame_used, "children", measured.child_calls)

    exact = Work(work_limit=measured.packed_work)
    assert reconstruct(source, root / "exact", C_ID, exact,
                       chain_cap=4, frame_cap=frame_used, slice_cap=measured.scratch)[0] == C
    print("Exact chain, frame-work, packed-work and scratch caps admitted")
    there = "LIMIT_EXCEEDED:"
    must_refuse(root,source,"chain-over",there+"packed_chain_frames",chain_cap=3)
    must_refuse(root,source,"frame-over",there+"frame_work_bytes",frame_cap=frame_used-1)
    must_refuse(root,source,"work-over",there+"packed_work",work_cap=measured.packed_work-1)
    must_refuse(root,source,"slice-over",there+"slice_bytes",slice_cap=measured.scratch-1)

    packs = source / ".git" / "objects" / "pack"
    p1 = packs / ("pack-" + first + ".pack")
    raw = p1.read_bytes()
    p1.chmod(0o600)
    changed = bytearray(raw)
    changed[12] ^= 1
    p1.write_bytes(changed)
    # A2 is still a valid representation when its own ordinary pack is used.
    git(source, "verify-pack", "-v", str(packs / ("pack-" + second + ".idx")))
    must_refuse(root,source,"physical-crc","GIT_INSPECTION_FAILED")

    # A self-consistent bad source catalog claims wrong content for A1.
    # B1 and C use literal deltas, so checking C alone would still succeed.
    (packs / ("pack-" + first + ".idx")).unlink()
    p1.unlink()
    replacement = frame(3, b"object X")
    synthetic_pack(source, "pack-0000000000000000000000000000000000000000",
                   [(A_ID,replacement),(B_ID,frame(6,insert_delta(B),ofs(len(replacement))))])
    must_refuse(root,source,"physical-wrong-oid","GIT_INSPECTION_FAILED",expected_calls=3)

    cycle = root / "cycle"
    cycle_fixture(cycle)
    must_refuse(root,cycle,"cycle-refused","GIT_INSPECTION_FAILED")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rsp-f56-") as directory:
        main(Path(directory))
