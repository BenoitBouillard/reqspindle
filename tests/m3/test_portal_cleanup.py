"""RSP-TST-059 POSIX cleanup subset tests on disposable trees."""

from hashlib import sha256
import sys

import pytest

from reqspindle.filesystem import open_directory
from reqspindle.portal import cleanup
from reqspindle.portal.destination import UnsafeDestination, lock_existing_parent
from reqspindle.portal.native_identity import identity_for_handle

pytestmark = pytest.mark.skipif(sys.platform not in {"darwin", "linux"}, reason="POSIX cleanup adapter")


@pytest.fixture
def obsolete(tmp_path):
    directory = tmp_path / "backup"
    directory.mkdir()
    content = {"a": b"old a\n", "sub/b": b"old b\n"}
    for path, data in content.items():
        file = directory / path
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(data)
    with open_directory(directory) as opened:
        identity = identity_for_handle(opened.descriptor).wire()
    if identity["birth_ns"] is None:
        pytest.skip("This filesystem cannot establish the required directory birth identity")
    inventory = tuple({"path": path, "size": len(data), "sha256": sha256(data).hexdigest()}
                      for path, data in content.items())
    return directory, identity, inventory


@pytest.mark.parametrize("foreign", ["extra", "modified"])
def test_foreign_members_stop_cleanup_before_any_unlink(tmp_path, obsolete, foreign):
    directory, identity, inventory = obsolete
    changed = directory / ("foreign" if foreign == "extra" else "sub/b")
    changed.write_bytes(b"foreign")
    with lock_existing_parent(tmp_path / "portal") as plan:
        with pytest.raises(UnsafeDestination):
            cleanup.remove_verified_subset(plan.anchor, directory.name, identity, inventory, plan.recheck)
    assert (directory / "a").read_bytes() == b"old a\n"
    assert changed.read_bytes() == b"foreign"


def test_cleanup_resumes_only_the_expected_subset_after_interruption(tmp_path, obsolete, monkeypatch):
    directory, identity, inventory = obsolete
    peer = tmp_path / "unrelated"
    peer.write_bytes(b"preserve")
    with lock_existing_parent(tmp_path / "portal") as plan:
        original = cleanup.os.unlink

        def interrupted(name, **kwargs):
            if name == "b":
                raise OSError("injected cleanup interruption")
            return original(name, **kwargs)

        with monkeypatch.context() as patch:
            patch.setattr(cleanup.os, "unlink", interrupted)
            with pytest.raises(OSError, match="cleanup interruption"):
                cleanup.remove_verified_subset(plan.anchor, directory.name, identity, inventory, plan.recheck)
        assert not (directory / "a").exists()
        assert (directory / "sub/b").read_bytes() == b"old b\n"
    with lock_existing_parent(tmp_path / "portal") as plan:
        cleanup.remove_verified_subset(plan.anchor, directory.name, identity, inventory, plan.recheck,
                                       allow_missing=True)
    assert not directory.exists()
    assert peer.read_bytes() == b"preserve"
