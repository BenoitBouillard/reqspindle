"""RSP-TST-059 Windows native identity readback probe."""

import sys

import pytest

from reqspindle.filesystem import open_directory
from reqspindle.portal.windows_identity import identity_for_windows_handle

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Native Windows test")


def test_native_windows_identity_survives_rename_and_distinguishes_recreation(tmp_path):
    original = tmp_path / "before"
    original.mkdir()
    with open_directory(original) as opened:
        before = identity_for_windows_handle(opened.descriptor)
    renamed = tmp_path / "after"
    original.rename(renamed)
    with open_directory(renamed) as opened:
        assert identity_for_windows_handle(opened.descriptor) == before
    original.mkdir()
    with open_directory(original) as opened:
        assert identity_for_windows_handle(opened.descriptor) != before
    assert len(before.file_id) == 32
    assert before.volume.startswith("Volume{")
