"""Installed CLI and scheduling acceptance for RSP-TST-334."""

from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sysconfig
import time

from PIL import Image
import pytest
import yaml

from conftest import commit

CLI = Path(sysconfig.get_path("scripts")) / "reqspindle"
STATUS = "/__reqspindle/status.json"


def request(port, path, headers=None):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def eventually(predicate, timeout=12):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            result = predicate()
            if result:
                return result
        except OSError:
            pass
        time.sleep(0.1)
    pytest.fail("The expected live preview state did not arrive")


@contextmanager
def preview(project, tmp_path):
    temporary = tmp_path / "temporary"
    temporary.mkdir()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, TMPDIR=str(temporary))
    invocation = [CLI, "serve", "--project", project, "--port", str(port)]
    with subprocess.Popen(invocation, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        try:
            eventually(lambda: request(port, STATUS)[0] == 200)
            occupied = subprocess.run(invocation, env=env, capture_output=True, timeout=10)
            assert occupied.returncode == 2 and b"Live preview failed on port" in occupied.stderr
            yield port
        finally:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
            stdout, stderr = process.communicate(timeout=15)
            assert process.returncode == 0, (stdout, stderr)
    assert not list(temporary.iterdir())
    with pytest.raises(OSError):
        request(port, STATUS)


def status(port):
    code, body = request(port, STATUS)
    assert code == 200
    return json.loads(body)


def manifest(port):
    code, body = request(port, "/manifest.json")
    assert code == 200
    return json.loads(body)


def successful(port, after=0):
    def wait():
        current = status(port)
        if current["generation"] > after and current["error"] is None:
            return current["generation"]
    return eventually(wait)


def test_334_standalone_generation_and_operational_recovery(project_factory, tmp_path):
    project = project_factory()
    config = project / "reqspindle.yaml"
    data = yaml.safe_load(config.read_text())
    data.update(config_version="0.5", context="standalone", documents=["guide.md"],
                portal={"resources": {"include": ["image.png"]}})
    config.write_text("[invalid")
    document = project / "guide.md"
    document.write_text("# Guide\n\n![Example](image.png)\n")
    image = project / "image.png"
    Image.new("RGB", (4, 3), "teal").save(image)
    with preview(project, tmp_path) as port:
        eventually(lambda: status(port)["error"])
        assert status(port)["generation"] == 0
        assert request(port, "/")[0] == 503
        config.write_text(yaml.safe_dump(data))
        generation = successful(port)
        assert request(port, "/")[0] == 200
        assert request(port, "/", {"Host": "other.invalid"})[0] == 400
        for path in ("/.git/HEAD", "/../reqspindle.yaml", "/%2e%2e/reqspindle.yaml",
                     "/__reqspindle/../manifest.json", "/guide.md"):
            assert request(port, path)[0] == 404

        initial_resource, = manifest(port)["resources"]
        document.write_text(document.read_text() + "\nNew text\n")
        Image.new("RGB", (4, 3), "red").save(image)
        added = project / "artifacts/extra.yaml"
        added.write_text("schema_version: '0.1'\nartifacts: []\n")
        number = successful(port, generation)
        assert number == generation + 1
        time.sleep(2.2)
        assert status(port)["generation"] == number
        resource, = manifest(port)["resources"]
        assert resource["sha256"] != initial_resource["sha256"]
        added.rename(added.with_suffix(".md"))
        generation = successful(port, number)
        code, proof = request(port, "/generation.json")
        assert code == 200 and json.loads(proof)["input"]["mode"] == "diagnostic_only"
        added.with_suffix(".md").unlink()
        generation = successful(port, generation)
        assert manifest(port)["resources"] == [resource]
        assert json.loads(request(port, "/generation.json")[1])["input"]["mode"] == "engineering"

        before = manifest(port)
        config.write_text("[invalid")
        eventually(lambda: status(port)["error"])
        assert status(port)["generation"] == generation and manifest(port) == before
        data["project"] = "Updated local project"
        config.write_text(yaml.safe_dump(data))
        generation = successful(port, generation)
        assert b"Updated local project" in request(port, "/")[1]
        commit(project)
        successful(port, generation)
        fresh = tmp_path / "fresh"
        subprocess.run([CLI, "build", "--project", project, "--output-dir", fresh],
                       check=True, capture_output=True)
        assert manifest(port) == json.loads((fresh / "manifest.json").read_bytes())


def test_334_federated_source_edits_and_availability(project_factory, tmp_path):
    members = {key: project_factory(name=key) for key in ("first", "second")}
    for key, project in members.items():
        config = project / "reqspindle.yaml"
        data = yaml.safe_load(config.read_text())
        data.update(config_version="0.4", context="federated-source")
        data["sources"][0].update(key=key, namespaces=[key.upper()])
        for path in (project / "artifacts").iterdir():
            path.write_text(path.read_text().replace("DEMO-", f"{key.upper()}-"))
        config.write_text(yaml.safe_dump(data))
        commit(project)
    project = tmp_path / "integration"
    project.mkdir()
    config = project / "reqspindle.yaml"
    data = {"config_version": "0.4", "context": "federated-project", "project": "Combined",
            "sources": {key: f"../{key}" for key in members}}
    config.write_text(yaml.safe_dump(data))
    with preview(project, tmp_path) as port:
        generation = successful(port)
        before = manifest(port)["generation_id"]
        second = members["second"] / "artifacts/health-check.md"
        second.write_text(second.read_text().replace("Respond to a health request", "Report system health"))
        generation = successful(port, generation)
        assert manifest(port)["generation_id"] != before
        disappeared = members["second"].with_name("relocated")
        members["second"].rename(disappeared)
        generation = successful(port, generation)
        assert json.loads(request(port, "/generation.json")[1])["input"]["mode"] == "diagnostic_only"
        data["sources"]["second"] = "../relocated"
        config.write_text(yaml.safe_dump(data))
        successful(port, generation)
        assert json.loads(request(port, "/generation.json")[1])["input"]["mode"] == "engineering"


def test_334_schedules_follow_up_for_changes_during_build(monkeypatch, tmp_path):
    from reqspindle import preview as module

    now = 0.0
    observed = 0
    builds = []

    def regenerate(*_):
        nonlocal observed
        builds.append((now, observed))
        if len(builds) == 1:
            observed = 1  # An edit during generation.
        return None, None

    def sleep(wait):
        nonlocal now, observed
        now += wait
        if now == 0.5:
            observed = 2  # A further edit in the coalescing interval.
        if now > 1:
            raise KeyboardInterrupt

    class Monitor:
        def sample(self):
            return observed

    class Server:
        def update(self, *_):
            pass

    monkeypatch.setattr(module, "PreviewInputs", lambda _: Monitor())
    monkeypatch.setattr(module, "_regenerate", regenerate)
    monkeypatch.setattr(module.time, "monotonic", lambda: now)
    monkeypatch.setattr(module.time, "sleep", sleep)
    with pytest.raises(KeyboardInterrupt):
        module._watch(tmp_path, tmp_path, Server(), lambda _: None)
    assert builds == [(0, 0), (1, 2)]
