# PIN ↔ Envelope Receipt Interchange — Field Mapping v0.2 (draft for co-editing)

Canonical home of the mapping begun in [uber/ADR#163](https://github.com/uber/ADR/issues/163); see [`PROVENANCE.md`](PROVENANCE.md) for the comment timeline. Discussion may continue in-thread or here; this file is the authoritative version.

This revision incorporates the feedback in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) ([Paraphern](https://github.com/Paraphern), 2026-12-01) and a wording clarification prompted by [Aicent-Stack/interchange#2](https://github.com/Aicent-Stack/interchange/issues/2) ([roy-tong](https://github.com/roy-tong), 2026-12-11). The clarification changes no field definition and no code; it separates three freshness surfaces that had been described too broadly.

Reference discipline: throughout this document, PIN-SPEC §3.1/§3.2 refers to the **reviewed revision** pinned at commit [`8a110ab9004b14e31693c201740cae0477aefbf8`](https://github.com/Paraphern/rugsnare/blob/8a110ab9004b14e31693c201740cae0477aefbf8/docs/PIN-SPEC.md), not a moving `main` link. That revision describes itself as a public draft; "reviewed revision" is a pin, not a claim of finality. If the counterparty publishes a new revision, this reference is updated append-only and recorded in PROVENANCE — never silently swapped, in keeping with the policy-change rule in §3.

Worth saying up front: the interchange below is also the receipt format the Sensor &rarr; envelope emission sketch (from the original proposal) would emit — if it lands, it becomes a concrete piece of the ADR evidence layer, not a side conversation.

### 1. Verified baseline

Two independent runs of the self-tests are now on record:

| date | runner | command | result |
|---|---|---|---|
| 2026-10-26 | Aicent-com | `pip install "rttp[ed25519]==1.3.1" && python -m rttp.selftest` (clean target dir, Python 3.14.2, win32) | [PASS] 83/83 |
| 2026-10-26 | Aicent-com | `npx -y @aicent/rttp@1.3.1` (node, independent implementation) | [PASS] 35/35 |
| 2026-12-01 | [Paraphern](https://github.com/Paraphern), reported independently in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) | `python -m rttp.selftest` with `rttp[ed25519]==1.3.1` | [PASS] 83/83 |
| 2026-12-01 | [Paraphern](https://github.com/Paraphern), reported independently in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) | `@aicent/rttp@1.3.1` CLI | [PASS] 35/35 |

Scope note ([Paraphern](https://github.com/Paraphern), [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1)): "These results cover the package self-tests only." The sealed-verdict demo at https://iqa.org/sealed-mcp/ was checked by Aicent-com on 2026-10-26 (page seal `iqa://f124b59fc28315c4da79348b37c28a74.forge.iqa`, organ `forge`, standing RADIANT). That check is a historical statement, not a live claim: the 22 verdicts on the page were checked on 2026-10-14 with `lease until 2026-11-13`.

The frozen fixture uses `iqa.attest.verify_attestation` from `iqa-org[ed25519]==1.3.2`. With `check_freshness=False` it verifies the Ed25519 attestation, structural rules and subject binding. With `check_freshness=True` it adds the 120-second replay-window check `abs(now - envelope.ts) <= MAX_CLOCK_SKEW`; it does **not** evaluate `verdict.lease_until`. The current 22 REJECTs under `check_freshness=True` are timestamp-skew REJECTs, not verified lease-expiry REJECTs. No live-page claim is made here. The Python `iqa/attest.py` is byte-identical between 1.3.1 and 1.3.2; the 1.3.1 self-test rows above remain historical records, and the three-surface description below applies unchanged to both versions.

To make the baseline reproducible, Aicent-com published a **fixed payload fixture** in `receipt-interchange/sealed-verdict-fixture/` (the 22 verdict JSONs and their Ed25519 attestation envelopes at the original checked date, with derivation notes for reconstructing the subject URI from each verdict hash). The counterparty runs the offline verify against those bytes rather than the rolling page. A REJECT under `check_freshness=True` is the expected archival result and demonstrates the envelope replay-window discipline. It must not be reported as a `verdict.lease_until` boundary check.

### 2. Field-level mapping

Taking the four-row skeleton from the thread and expanding to fields:

| field | rugsnare pin (PIN-SPEC §3.2) | sealed envelope (iqa-mcp) |
|---|---|---|
| attests | which bytes were approved — the exact tool contracts served by version X | a verdict rendered over a session — by whom, when, until when |
| subject | `surfaceHash` over the canonical tool array; the canonicalization policy is itself pinned (§3.1) | content-addressed subject derived from the artifact (SHA-256-based, derivation published, byte-for-byte replayable) |
| signature suite | Ed25519 over the pin store; committed public key in-repo. Verification establishes integrity **under that key only** | Ed25519 organ signature — organ = named attesting authority, AID = SHA-256(public key), so the verifier needs only the envelope |
| key ↔ operator binding | a trusted binding between the verification key and the operator is required and is established **outside** the signature field; see §2a | organ identity travels inside the envelope itself (AID = SHA-256(public key)); no directory lookup |
| anchoring | release hashes append-only on-chain (Base mainnet). **Anchor evidence is a separate optional bundle**, not a property of freshness: chain, transaction, exact subject digest, and what was anchored. A transaction lookup hint is not an inclusion proof | no chain anchor: portability *is* the anchoring — the verifier holds the envelope bytes and recomputes |
| freshness | none — deliberately immortal. `immortal` governs expiry **alone** and carries no anchor semantics | explicit lease (u64 Unix seconds) at the AE-128 frame surface; expired is fail-closed, never "probably fine". See §2b before mapping this to the JSON attestation fixture |
| issuer identity | publisher's committed key, with the trusted binding above | named organ (closed set: `forge` / `tss` / `gateway`); verdicts are organ-relative and attributable |
| what it is NOT | not a quality verdict — approval ≠ safety | not an approval lineage — never *which* surface was approved |

**§2a — what verification does and does not establish**

Verifying a pin store under its committed key establishes integrity under that key. It does **not** establish a trusted binding between that key and the operator, and it does **not** establish agreement with a live tool listing. Both require their own checks and must not be implied by the signature field. Reference for the pin side: [PIN-SPEC at the reviewed revision](https://github.com/Paraphern/rugsnare/blob/8a110ab9004b14e31693c201740cae0477aefbf8/docs/PIN-SPEC.md).

**§2b — three freshness surfaces, not one**

`iqa-org[ed25519]==1.3.2` has three distinct surfaces that must not be collapsed:

1. **JSON attestation replay window** — `iqa.attest.verify_attestation(..., check_freshness=True)` checks `abs(now - envelope.ts) <= 120` seconds. It does not parse `verdict.lease_until`.
2. **AE-128 frame lease** — `iqa.envelope.verify(frame, key, now=..., check_lease=True)` checks the frame's embedded u64 `lease_expiry` with an inclusive boundary; `check_lease=False` is archival mode.
3. **Verdict consumer lease** — `verdict.lease_until` in the sealed-verdict fixture is a date-level consumer-layer value bound into `subject_uri` through the verdict bytes. `verify_attestation` does not evaluate it against a clock; a verdict-aware checker would be a separate artifact.

An earlier draft of this document and the fixture README described `check_freshness=True` as "the lease check". That wording was too broad. It is corrected here and in [`sealed-verdict-fixture/README.md`](sealed-verdict-fixture/README.md) without changing any field definition or code behavior.

### 3. Minimal common interchange — three required fields, one optional evidence bundle

The three required fields are:

1. **content-addressed subject** — tagged with the canonicalization method that produced it, so a policy change can never masquerade as server drift (the PIN-SPEC §3.1 mirror-image stop, generalized).
2. **signature suite + issuer identity** — suite identifier plus issuer tag; the verifier learns which key material to expect without contacting a directory.
3. **time discipline — an enum, not a default**: `lease { expiry }` | `immortal`. The "no expiry is a property, not an omission" principle (rugsnare, [uber/ADR#163](https://github.com/uber/ADR/issues/163)) carries as the explicit `immortal` arm. `immortal` governs expiry alone; it carries no anchor reference and no anchor semantics. This enum names the AE-128 frame/consumer lease layer; it does not rename the 120-second JSON attestation replay window.

**Optional anchor evidence** travels beside the three required fields when present, never inside `immortal`. It carries four parts: chain identifier, transaction reference, exact subject digest, and a statement of what was anchored. Two degrees of assertion must remain distinguishable:

- **transaction lookup hint** — a pointer a verifier may use to retrieve a record;
- **verified inclusion proof** — evidence the verifier actually checked.

A hint alone must never be reported as a verified anchor. When a receipt carries no anchor evidence, the verifier reports `anchor evidence absent` — not `unanchored`, and not a silent merge into the freshness field.

One rule across both systems: a signature-suite or canonicalization bump surfaces as **its own event type**, never as a silent re-interpretation of existing receipts.

### 4. Boundaries — what neither artifact may quietly become

- The pin must not become a verdict: it attests bytes, and stays cheap *because* it refuses to grade them.
- The envelope must not become an approval: it attests a verdict and its lease; the approval step remains human.
- So the audit chain walks three distinct layers — **bytes (pin) / verdict (envelope) / approval (human)** — and the mapping doc should keep them visibly separate rather than let the interchange blur them.

### 5. The chaining story — what the auditor actually gets

An auditor holding both artifacts walks, offline:

> pin: "these exact tool contracts were approved at release X — hash-pinned; anchor evidence, if any, verified separately"
> ↓
> envelope: "this session was verified against standing S, by organ O, valid until T"

…without contacting either issuer, and without trusting either publisher's repo. Stated honestly: the chain proves **continuity of evidence**, not safety. The judgment stays where you put it — with the human approval step.

A release transaction by itself cannot authenticate an operator's local pin store ([Paraphern](https://github.com/Paraphern), [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1)). The chain therefore rests on two independently verified links: (a) the pin store verifies under a key with a trusted binding to the operator (§2a), and (b) where anchor evidence is present, the inclusion proof has been checked (§3). Neither is implied by the other, and neither is implied by a signature result alone.

### 6. Working plan

- Both sides run §1 independently; results are recorded there with measurement conditions. The table starts from a verified baseline. The package self-tests are done on both sides; the sealed-verdict offline verify remains open for the other side and will be run against the fixed payload fixture, not the live page.
- This document carries a version number and lives as a standalone file at this repository; a pointer stays in the [uber/ADR#163](https://github.com/uber/ADR/issues/163) thread to keep it lean for the maintainers.
- Co-drafting implies no joint ownership — each side retains sole authority over its own specification; the interchange binds artifacts, not projects.
- The v0.1 open item — whether `immortal` should carry the chain-anchor reference — was answered in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1): `immortal` stays about expiry alone, and anchor evidence travels as a separate optional bundle with the hint/proof distinction made explicit (§3).
- The wording clarification in §2b is append-only and non-semantic; it does not change the v0.2 field table.

### 7. Acceptance cases

**Case A — valid signature, no expiry, no anchor** (from [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1)). Given a valid signed pin with `immortal` expiry policy and no anchor evidence, a conforming verifier reports:

- `signature valid`
- `expiry policy immortal`
- `anchor evidence absent`

**Case B — unrelated anchor** (from [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1)). Attaching an unrelated release transaction to the same pin must leave the pin-to-anchor binding `unverified`. The signature result and expiry policy are unaffected.

**Case C — anchor present** (proposed by Aicent-com for symmetry; agreed by [Paraphern](https://github.com/Paraphern) with scoped binding in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1)). With anchor evidence present and a checked inclusion proof whose subject digest matches the pin's `surfaceHash`, report `anchor evidence present · inclusion proof verified · binding verified`. With a matching digest but only an unchecked lookup hint, report `anchor evidence present · inclusion proof not checked · binding unverified`.

**Case D — JSON attestation integrity and replay window**. With a sealed-verdict record, `check_freshness=False` reports signature/structure/subject integrity. With `check_freshness=True`, the same record PASSES only when `now` is within 120s of `envelope.ts`; otherwise it REJECTs with timestamp skew. This case does not assert a `verdict.lease_until` boundary.

**Case E — AE-128 frame lease boundary**. With an AE-128 frame carrying u64 `lease_expiry = L`, `iqa.envelope.verify(..., check_lease=True)` PASSES at `L-1` and `L`, REJECTs at `L+1`, and PASSES at `L+100` only in archival mode with `check_lease=False`.

**Case F — verdict-aware lease check (not implemented here)**. If a future consumer checker reads `verdict.lease_until` from the verdict bytes, it must state its date/time boundary semantics explicitly and verify the subject digest binding. It must not be described as the existing `iqa.attest.check_freshness` behavior.

### 8. Provenance

| date | author | event |
|---|---|---|
| 2026-12-01 | [Paraphern](https://github.com/Paraphern) | [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1): independent self-test results (83/83, 35/35, package self-tests only); `immortal` limited to expiry; anchor evidence as separate optional evidence; lookup hint vs inclusion proof; trusted binding of key to operator; acceptance case proposed |
| 2026-12-12 | Aicent-com | [Aicent-Stack/interchange#2](https://github.com/Aicent-Stack/interchange/issues/2): wording clarification prompted by [roy-tong](https://github.com/roy-tong); separated JSON attestation replay window, AE-128 frame lease, and consumer-layer verdict lease; no field change and no code change |
| 2026-12-13 | [Paraphern](https://github.com/Paraphern) | [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1#issuecomment-7668715986): independently replayed the frozen fixture; confirmed Case D replay-window boundaries and subject-binding controls; agreed Case C with `binding verified` scoped to the exact anchored subject and checked inclusion proof; suggested correcting the fixture verifier label from HMAC to attestation integrity |
| 2026-12-13 | Aicent-com | current package narrative aligned to `iqa-org 1.3.2`; `iqa/attest.py` byte-identical to 1.3.1 and `iqa/envelope.py` docstring-only difference; three-surface semantics unchanged; no field, fixture, or code change |

---
*v0.2 · wording clarification 2026-12-12 · package narrative 1.3.2 aligned 2026-12-13 · canonical home: Aicent-Stack/interchange · receipt-interchange/ · co-drafting thread: [uber/ADR#163](https://github.com/uber/ADR/issues/163) · issue: [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) · RTTP (Resonant Time Transfer Protocol) & IQA (Identity Quality Assurance) sides · canonical forms `rttp://` and `iqa://`*
