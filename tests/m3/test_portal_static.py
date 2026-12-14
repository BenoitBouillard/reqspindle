"""RSP-TST-037/045/053 static status and selected-diagnostic slices."""

from hashlib import sha256
import json
from pathlib import Path

from reqspindle.portal.input import freeze_input
from reqspindle.portal.inventory import StageSink
from reqspindle.portal.static import render_status_pages
from reqspindle.report import render_json
from reqspindle.rules import catalogue

FIXTURES = (Path(__file__).resolve().parents[2] /
            "docs/planning/m3-implementation/fixtures")


def test_status_pages_preserve_exact_selected_records_and_relative_routes():
    data = json.loads((FIXTURES / "normalized-input-1.valid.json").read_bytes())
    # The historical fixture's diagnostic records are the oracle. The current
    # evaluator supplies its installed catalogue independently of those records.
    data.update(input_version=2, catalogue=catalogue(), coverage=None,
                coverage_policy=None, traceability_facts=None)
    original = data["diagnostics"][0]
    data["diagnostics"] = [{**original, "message": f"Case {ordinal} <script>literal</script>"}
                           for ordinal in range(13)]
    data["diagnostic_scope"] = [
        {"ordinal": ordinal, "record_sha256": sha256(render_json(record)).hexdigest(),
         "fact": {"availability": "unavailable"}}
        for ordinal, record in enumerate(data["diagnostics"])
    ]
    data["evaluation"]["summary"]["errors"] = 13
    data["evaluation"]["restitution"]["diagnostic_counts"].update(detected=13, exported=13)
    data["portal_options"]["presentation.page_size"]["value"] = 10
    files = {}
    render_status_pages(freeze_input(data), StageSink(files.__setitem__), generator_version="0.3.0")
    proof = json.loads(files["generation.json"])
    assert proof["input"]["diagnostics"] == data["diagnostics"]
    assert "output_dir" not in proof["input"]["options"]
    first = files["diagnostics/index.html"].decode()
    second = files["diagnostics/p/2.html"].decode()
    assert 'href="p/2.html"' in first and 'href="../index.html"' in second
    assert 'href="../../assets/' in second
    assert first.count('id="diagnostic-') == 10
    assert second.count('id="diagnostic-') == 3
    assert "Case 12 &lt;script&gt;literal&lt;/script&gt;" in second
    assert "Case 12 <script>" not in second
    dashboard = files["index.html"].decode()
    for label in ("Qualification if activated", "Blocking errors", "Git revision"):
        assert label in dashboard
        assert label not in first
        assert label not in second
    assert 'class="portal-status"' in dashboard
    assert all('class="portal-status"' not in html for html in (first, second))
