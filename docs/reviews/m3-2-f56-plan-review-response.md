# M3.2 targeted F56 response

Reviewed planning revision 89005b26fa846981aec6122b80873535deeff733, tree 6eb6f9be6e8bb1667a44391521af20cf69cf7661. Approved engineering baseline b46559127935af21b4a530c81282354bc5f2820b. The final targeted review left F56 as the only technical plan blocker, with F38 dependent on its resolution. This record proposes closure for independent review.

## Owner decision

Linux feasibility is sufficient for plan approval. Native macOS and Windows filesystem feasibility and conformity are deferred to implementation and remain mandatory before implementation acceptance. The earlier native plan-approval gate in the historical response is superseded by this decision. The revised I3, I4 and I6 criteria retain native source-confinement and write-protocol verification without changing support, safety or scope. The previous dispositions for F39, F40, F54 and F55 remain accepted. [Implementation gates](../planning/m3-2/implementation.md)

## Correction and evidence

Cycle detection now follows the exact selected physical locators after resolving each dependency. The scratch pack preserves physical edges through OFS distances, with one entry per selected physical occurrence. Trusted Git reconstructs each frame. Its computed index is compared against expected source identities by scratch offset before final result verification. This also rejects a bad intermediate frame when final-object verification alone would succeed. Deterministic REF selection and mandatory physical OFS admission still apply. The selected-frame budgets and bounded scratch transfer remain in effect. [Backend design](../planning/m3-2/object-backend.md)

Executed under Linux x86_64, Python 3.12.14, Git 2.56.1, installed published ReqSpindle v0.3.1 wheel with SHA-256 811bce46c5f2f5161ed5d2b995136dba8c1f7a4e370f6d5eecd57f2c7aa01dd1. All source and scratch mutations were in disposable fixtures.

```sh
p=docs/planning/m3-2/evidence/revision-5
/tmp/rsp-m32-venv/bin/python "$p/mixed_frames.py"
(cd "$p" && sha256sum -c SHA256SUMS)
```

| Oracle | Actual result |
| --- | --- |
| Source packs independently verify with Git and yield C through A1 and A2, distinct physical frames with the same OID. | Both Git packs verified. Selected base-first path A1/B1/A2/C2 had source offsets 12/29/29/69, with the two offset-29 frames in different packs. All four scratch frame identities matched by offset. C bytes 6f626a6563742043 and OID fbfbeedbd3aba92047abc9d36424b78df3f531d8 matched. |
| Corrupt required A1 while retaining valid A2. | Stale CRC refused before scratch execution. A separate self-consistent corrupted catalog with a wrong intermediate frame OID was refused by the scratch offset/identity check before cat-file delivery. |
| Revisit an active physical locator in a genuine dependency cycle. | Refused before scratch execution. The circular fixture uses a synthetic catalog since Git does not produce an index for a genuine cycle. |
| Admit the exact limit and reject one over. | Exact caps admitted four physical frames, 73 frame-work bytes, 204 packed-work bytes and a 112-byte scratch pack. Lowering each cap by one independently refused before invoking scratch Git. |

[Probe and raw evidence](../planning/m3-2/evidence/revision-5/). This focused seam uses SHA-1 and v2 indexes. The existing Linux evidence for other storage encodings and catalog scalability remains applicable. Full production integration, native conformity, and end-to-end acceptance remain implementation work. Proposed disposition is ready for final independent closure review of F56 and dependent F38. Production implementation requires explicit owner approval.
