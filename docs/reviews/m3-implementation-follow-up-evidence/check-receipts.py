"""Inject deterministic-test result mismatches and verify retained evidence."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile

import pytest

root = Path.cwd()
sys.path.insert(0, str(root / "tests"))
from conftest import project_factory

spec = importlib.util.spec_from_file_location("historical_cli", root / "tests/acceptance/test_cli.py")
test = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test)
sys.path.insert(0, str(root / "tests/m2"))
from harness import payload
test.payload = lambda process, status: payload(process, "validate", status)
cli = test.cli
sentinel_out = b"review stdout sentinel\n"
sentinel_err = b"review stderr sentinel\n"
for target, copied_invocation in (("clean", 1), ("invalid", 2)):
    copied = [0]

    def modified(project, *args, **kwargs):
        if project.name == "second":
            copied[0] += 1
            if copied[0] == copied_invocation:
                return subprocess.CompletedProcess(args, 9, sentinel_out, sentinel_err)
        return cli(project, *args, **kwargs)

    test.cli = modified
    with tempfile.TemporaryDirectory(prefix="m3-follow-receipts-") as directory:
        base = Path(directory)
        with pytest.raises(pytest.fail.Exception) as failure:
            test.test_deterministic_reports(project_factory.__wrapped__(base), base)
        assert f"{target} reports differ" in str(failure.value)
        assert "copy exited 9" in str(failure.value)
        assert repr(sentinel_out) in str(failure.value)
        assert repr(sentinel_err) in str(failure.value)
        assert (base / f"{target}-copy.stdout").read_bytes() == sentinel_out
        assert (base / f"{target}-copy.stderr").read_bytes() == sentinel_err
        for repo in ("project", "second"):
            for key, expected in (("maintenance.auto", "false"), ("gc.auto", "0")):
                actual = subprocess.check_output(["git", "-C", base / repo, "config", "--local", key], text=True)
                assert actual.strip() == expected
        print(f"{target}: exact stdout/stderr and exit 9 captured; both fixture clones use local maintenance controls")
