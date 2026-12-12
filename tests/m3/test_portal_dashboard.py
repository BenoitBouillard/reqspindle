"""Verify RSP-TST-125 and RSP-TST-127 against the installed portal generator."""

from html import unescape
import json
import re
import sys

import pytest

from conftest import git
from test_portal_build import build

pytestmark = pytest.mark.skipif(sys.platform not in {"linux", "darwin"}, reason="POSIX portal output")


def facts(fragment):
    return {
        unescape(name): unescape(re.sub(r"<[^>]*>", "", value))
        for name, value in re.findall(r"<dt>([^<]+)</dt><dd>(.*?)</dd>", fragment)
    }


@pytest.mark.parametrize("profile", ["compliant", "warning", "error", "invalid"])
def test_dashboard_health_and_requirements(project_factory, tmp_path, profile):
    root = project_factory()
    artifacts = root / "artifacts"
    for existing in artifacts.iterdir():
        existing.unlink()
    states = ["draft", "draft", "in_review", "approved", "obsolete"]
    requirements = [
        {"id": f"DEMO-REQ-{index:03}", "type": "requirement", "title": f"Requirement {index}",
         "status": state, "description": "A standalone requirement."}
        for index, state in enumerate(states, 1)
    ]
    (artifacts / "requirements.yaml").write_text(json.dumps({"schema_version": "0.1", "artifacts": requirements}))
    config = root / "reqspindle.yaml"
    if profile in {"warning", "error"}:
        config.write_text(config.read_text().replace("0.1", "0.2")
                          + f"\npolicies: {{REQUIREMENT_WITHOUT_ALLOCATION: {{severity: {profile}}}}}\n")
    elif profile == "invalid":
        (artifacts / "invalid.yaml").write_text("[ invalid")

    output = tmp_path / "portal"
    exit_code, report = build(root, output)
    assert exit_code == 0
    html = (output / "index.html").read_text()
    assert "Search the project" not in html
    proof = json.loads((output / "generation.json").read_text())["input"]
    validation = report["validation"]
    health = html.split('<section class="dashboard-section dashboard-health"', 1)[1].split("</section>", 1)[0]
    assert facts(health) == {
        "Engineering integrity": validation["integrity"].replace("_", " "),
        "Blocking errors": str(validation["summary"]["errors"]),
        "Warnings": str(validation["summary"]["warnings"]),
        "Policy compliance": validation["policy_compliance"].replace("_", " "),
        "Validation outcome": validation["status"],
        "Evaluation": "Complete" if validation["evaluation_complete"] else "Incomplete",
    }
    assert 'href="diagnostics/index.html"' in health
    technical = html.split('<details class="portal-status">', 1)[1].split("</details>", 1)[0]
    details = facts(technical)
    assert details["Diagnostic completeness"] == ("Complete" if validation["diagnostics_complete"] else "Incomplete")
    assert details["Projection"] == ("Complete" if proof["facts"]["projection_complete"] else "Incomplete")
    assert details["Git revision"] == git(root, "rev-parse", "HEAD")
    assert details["Source state"] == validation["workspace"]
    assert 'href="provenance/index.html"' in technical

    indicators = dict(re.findall(r'data-indicator="([^"]+)">\s*.*?\s*<strong class="indicator-count">([^<]+)', html))
    lifecycle = dict(re.findall(r'data-lifecycle="([^"]+)">.*?<strong>([^<]+)', html))
    assert len(indicators) == 11
    if profile == "invalid":
        assert proof["graph"] is None
        assert report["generation"]["mode"] == "diagnostic_only"
        assert set(indicators.values()) == set(lifecycle.values()) == {"Unavailable"}
        assert "lifecycle-bar" not in html
        return

    assert indicators["requirement"] == "5"
    assert all(value == "0" for name, value in indicators.items() if name != "requirement")
    assert lifecycle == {"draft": "2", "in_review": "1", "approved": "1", "obsolete": "1"}
    assert 'viewBox="0 0 5 10"' in html
    assert re.findall(r'<rect class="lifecycle-\w+" x="(\d+)" width="(\d+)"', html) == [
        ("0", "2"), ("2", "1"), ("3", "1"), ("4", "1"),
    ]
    assert validation["graph_available"] and validation["integrity"] == "valid"
    if profile == "compliant":
        assert validation["status"] == "success" and validation["policy_compliance"] == "compliant"
    elif profile == "warning":
        assert validation["status"] == "success" and validation["policy_compliance"] == "non_compliant"
        assert validation["summary"]["warnings"] > 0
    else:
        assert validation["status"] == "invalid" and validation["policy_compliance"] == "non_compliant"
        assert validation["summary"]["errors"] > 0
