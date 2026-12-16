# M3.4 owner decision — browser-asset toolchain versions

Date: 2026-12-16. Decided by the project owner in the M3.4 correction session
on branch `work-m3.4`, after the independent combined review of
`7a98ad7c1188117f6c5d5971d70efb2132e441a0` raised verification obligation V3
(pinned browser-asset reproduction; REQ-085, REQ-093, REQ-354; TST-053,
TST-062, TST-331).

## Decision

- Exact Node.js and npm versions are no longer required. Developers and CI use
  a compatible Node.js release line supported by the Node.js project with its
  bundled npm.
- Dependency locking (`frontend/package-lock.json`) and installation with
  `npm ci` are preserved.
- Evidence that rebuilds or reproduces browser assets records the actual
  `node --version` and `npm --version`.
- Committed assets must be reproduced byte for byte under the same recorded
  toolchain.
- The existing M3.4 reproducibility evidence obtained with Node 26.15.0 and
  npm 11.21.3 is accepted. No rebuild with the previously pinned Node 24.22.3
  and npm 11.19.1 is required. V3 is closed.

No approved requirement or acceptance criterion pins Node.js or npm versions;
REQ-085 still excludes Node/npm at runtime. No amendment was necessary. All
other security, compatibility and verification obligations are unchanged.

## Applied changes

- `docs/local-development.md`: supported compatible versions, `npm ci`,
  version recording and same-toolchain byte reproduction.
- `.github/workflows/m3-checkpoint.yml`: Node 24 release line instead of
  24.22.3; records `node --version` and `npm --version` instead of asserting
  npm 11.19.1; the locked `npm ci`, rebuild and `git diff --exit-code` remain.

Historical planning and evidence records that cite Node 24.22.3/npm 11.19.1
describe the toolchain used at their revisions and are not rewritten.
