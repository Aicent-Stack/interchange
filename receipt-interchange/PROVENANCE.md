# Provenance

## Thread lineage ([uber/ADR#163](https://github.com/uber/ADR/issues/163) · [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1))

| date | author | event |
|---|---|---|
| 2026-10-08 | Aicent-com | proposal: portable offline-verifiable attestation for agent sessions (iqa-mcp) |
| 2026-10-21 | [Paraphern](https://github.com/Paraphern) | rugsnare introduced; ATTESTATION/VERDICT separation proposed; receipt-format comparison offered |
| 2026-10-22 | Aicent-com | accepted the comparison; proposed a field-level mapping; posted verified package numbers (rttp 1.3.1) |
| 2026-10-22 | [Paraphern](https://github.com/Paraphern) | four-row property skeleton; three-field minimal interchange; "Happy to co-draft in this thread when you start it." |
| 2026-10-23 | Aicent-com | mapping draft v0 prepared (not yet posted) |
| 2026-10-26 | Aicent-com | draft v0 posted in-thread with re-run baseline; v0.1 established here as the canonical version |
| 2026-12-01 | [Paraphern](https://github.com/Paraphern) | [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1): independent self-test runs (83/83, 35/35, package self-tests only); `immortal` limited to expiry; anchor evidence as separate optional evidence; lookup hint vs inclusion proof; key↔operator binding; acceptance case proposed |
| 2026-12-10 | Aicent-com | v0.2 published: pinned-review PIN-SPEC reference, fixed payload fixture, acceptance cases; [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) closed as completed |
| 2026-12-12 | Aicent-com | [Aicent-Stack/interchange#2](https://github.com/Aicent-Stack/interchange/issues/2): wording clarification prompted by [roy-tong](https://github.com/roy-tong); separated JSON attestation replay window, AE-128 frame lease, and consumer-layer verdict lease; no field change and no code change |
| 2026-12-13 | [Paraphern](https://github.com/Paraphern) | [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1#issuecomment-7668715986): independently replayed the frozen payload fixture with `iqa-org[ed25519]==1.3.1` (Ed25519); confirmed fixture SHA-256, subject binding, Case D clock boundaries, and signature/lease-mutation controls; agreed Case C with scoped binding; suggested correcting the script label from HMAC to attestation integrity |
| 2026-12-13 | Aicent-com | current package narrative aligned to [iqa-org 1.3.2](https://pypi.org/project/iqa-org/1.3.2/); historical 1.3.1 records retained; no field, fixture, or verification-semantics change |

## Verification log

| date | check | result |
|---|---|---|
| 2026-10-26 | PyPI `rttp[ed25519]==1.3.1` self-test (clean target dir, Python 3.14.2, win32) | [PASS] 83/83 |
| 2026-10-26 | npm `@aicent/rttp@1.3.1` self-check (node, independent implementation) | [PASS] 35/35 |
| 2026-10-26 | https://iqa.org/sealed-mcp/ live check | seal `iqa://f124b59fc28315c4da79348b37c28a74.forge.iqa` · organ `forge` · standing RADIANT · 22 verdicts · leases until 2026-11-13 |
| 2026-12-01 | [Paraphern](https://github.com/Paraphern) independent self-test runs reported in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) | PyPI `rttp[ed25519]==1.3.1` 83/83; `@aicent/rttp@1.3.1` CLI 35/35; scope: package self-tests only |
| 2026-12-10 | frozen payload fixture replay (`sealed-verdict-fixture/verify.py`, `iqa-org[ed25519]==1.3.1`) | subject URI 22/22 match; integrity PASS 22/22 with `check_freshness=False`; replay-window REJECT 22/22 with `check_freshness=True`; sample reason `timestamp skew too large (4903337s > 120s) - replay?` |
| 2026-12-12 | `iqa-org==1.3.1` fixed-clock boundary check (Python 3.14.2, win32, installed package) | JSON attestation: PASS at `now=ts+1s`, REJECT at `now=ts+121s`; AE-128 frame lease: PASS at `L-1` and `L`, REJECT at `L+1`, archival PASS with `check_lease=False` |
| 2026-12-13 | [Paraphern](https://github.com/Paraphern) independent frozen-fixture replay reported in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) | fixture SHA-256 `7c561d29a22bf7b155225e3560de09e7e9898cbec3d019d92ca27fbfdff6631c` matched; subject URI recompute 22/22; integrity PASS 22/22 with `check_freshness=False`; freshness PASS at `now=envelope.ts-120s`, `envelope.ts`, `envelope.ts+120s`; REJECT at `±121s`; signature-zero and lease-mutation controls REJECT 22/22 |
| 2026-12-13 | package version alignment: [iqa-org 1.3.1](https://pypi.org/project/iqa-org/1.3.1/) vs [iqa-org 1.3.2](https://pypi.org/project/iqa-org/1.3.2/) | `iqa/attest.py` SHA-256 `54486f598350797dcb26c4d67ebf6bd41f024671fbfb6043475162997f52f623` in both; `iqa/envelope.py` differs only in the module docstring (companion draft v0.3 → draft-02 sec. 7.2); freshness and lease semantics unchanged |

## Archival note

The pre-canonical draft is retained in the project archive; this repository is the canonical home going forward. Substantive revisions are append-only in this table.
