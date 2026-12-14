# M4 candidate verification

## I1 Mixed-version authoring

Baseline 2544ec11346ad46774a5fca27dbd1c6dcfa59fe0. On Cloud Linux x86_64, Python 3.12.14, installed the source-built wheel in an isolated virtual environment. Ran `python -m pytest -q -rs tests/m4/test_authoring.py tests/m2/test_integrity.py tests/m32/test_next_id.py`. Result 99 passed, one native Windows junction case skipped under the approved platform amendment. The authoring cases cover mixed typed endpoints, duplicate identity across versions, YAML/Markdown precedence, ordered references and representative syntax refusals, and installed next-id 0.1. The separate historical `tests/unit/test_parsing.py` could not collect because it imports the removed `Report` class. It is outside the adopted M2/M3/M3.2 regression inventory.

Pending integration assertions for RSP-TST-217/218/228/232: I3 owns current graph serialization and readback of mixed records; I5 owns portal procedure presentation, configured links, dirty HEAD disclosure, inert reference behavior, and no-probe/no-prefetch evidence. I6 owns final wheel and baseline compatibility evidence.

## I2 Authoritative coverage and policy

On the same Cloud environment, installed the I2 wheel and ran `python -m pytest -q -rs tests/m4/test_coverage.py tests/m2/test_integrity.py`. Result 24 passed. Checked exact diamond rows and method masks, evidence invariance for all four outcomes, integer rounding boundaries, waiver/config identities in 0.2/0.3, independent coverage and policy settings, context/bypass, and clipping of a 1,002-diagnostic run with an exact invisible waiver and an invisible error. Retained the original root configuration and test lifecycle states.

I3 owns installed wire contracts and readback, recovery/null facts, waiver reason and diagnostic scope joins, and agreement between the selected diagnostic prefix and the same run's receipt. I4/I5 own scope and display parity. I6 owns complete baseline reconciliation and D11.

## I3 Versioned producer boundaries

On Cloud Linux x86_64/Python 3.12.14, installed the development wheel, refreshed the corrected package and schema files, and ran `python -m pytest -q -rs tests/m4 tests/m2/test_integrity.py`. Result 75 passed. Covered installed validate 0.3, rules 0.2 (44), policies 0.2 (16), build-result 0.2, proof v2 and portal 0.2. Observed complete policy rejection with retained facts, each publication policy with the requested gate, occupied-destination byte preservation, diagnostic-only generation, and null coverage on restitution recovery with retained policy totals. The planning build-result prototype described unreleased fields; the packaged schemas follow the reduced executable envelope with only the version and diagnostic contract changing.

Remaining candidate assignments include packaged wheel rerun, independent historical stage readback, rehashed kind, slot and range mutations, actual split assembly, diagnostic clipping/receipt tampering, finite-volume/resource measurements, and browser consumption of portal 0.2 in I5.

## I4 Traceability CLI and exports

On Cloud Linux x86_64/Python 3.12.14, ran `python -m pytest -q -rs tests/m4/test_traceability.py` against the refreshed development installation. Result 20 passed. Verified direct and expanded populations for all eight selectors, exact facet normalization, equivalent JSON and parsed CSV identities, canonical JSON bytes, guarded titles, complete empty output, option and selection exits, both formats and matrices rejecting last-target omission/substitution before stdout, positive short writes, and injected interruption after a prefix.

Remaining candidate assignments include assembled-wheel parity, non-mocked transport interruption, finite-volume spool failure and cleanup, producer-only memory and near-budget measurements, and browser/spreadsheet parity.

## I5 Portal and installed guides

Cloud Linux x86_64/Python 3.12.14, Node 24.22.3 and Chromium. Built from the locked frontend dependencies and installed a source-built wheel. The nested local-only Chromium smoke checked four byte-equivalent CLI/browser downloads, canonical ordering after changing view sort, a filtered projection with absent and hidden targets, the cross-matrix and keyboard navigation into the approved-covered catalogue. No outbound requests or uncaught page errors were observed. Frontend typecheck and build succeeded, and the 12 Node tests passed with loopback enabled. `reqspindle docs` exported the Quick Start with Linux/macOS coverage, the historical Windows boundary and M4 consultation instructions.

Remaining I6 checks include final frozen wheel/sdist parity, historical and current browser fixtures, source-link and assembly verification, browser resource/cancellation and large download measurements, and Calc text import.
