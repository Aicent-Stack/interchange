# PIN ↔ Envelope Receipt Interchange — Field Mapping v0.2 (draft for co-editing)

Canonical home of the mapping begun in [uber/ADR#163](https://github.com/uber/ADR/issues/163); see [`PROVENANCE.md`](PROVENANCE.md) for the comment timeline. Discussion may continue in-thread or here; this file is the authoritative version.

This revision incorporates the feedback in [Aicent-Stack/interchange#1](https://github.com/Aicent-Stack/interchange/issues/1) (Paraphern, 2026-12-01).

Reference discipline: throughout this document, PIN-SPEC §3.1/§3.2 refers to the **reviewed revision** pinned at commit [`8a110ab9004b14e31693c201740cae0477aefbf8`](https://github.com/Paraphern/rugsnare/blob/8a110ab9004b14e31693c201740cae0477aefbf8/docs/PIN-SPEC.md), not a moving `main` link. That revision describes itself as a public draft; "reviewed revision" is a pin, not a claim of finality. If the counterparty publishes a new revision, this reference is updated append-only and recorded in PROVENANCE — never silently swapped, in keeping with the policy-change rule in §3.

Worth saying up front: the interchange below is also the receipt format the Sensor &rarr; envelope emission sketch (from the original proposal) would emit — if it lands, it becomes a concrete piece of the ADR evidence layer, not a side conversation.

### 1. Verified baseline

Two independent runs of the self-tests are now on record:

| date | runner | command | result |
|---|---|---|---|
| 2026-10-26 | Aicent-com | `pip install "rttp[ed25519]==1.3.1" && python -m rttp.selftest` (clean target dir, Python 3.14.2, win32) | [PASS] 83/83 |
| 2026-10-26 | Aicent-com | `npx -y @aicent/rttp@1.3.1` (node, independent implementation) | [PASS] 35/35 |
| 2026-12-01 | Paraphern, reported independently in issue #1 | `python -m rttp.selftest` with `rttp[ed25519]==1.3.1` | [PASS] 83/83 |
| 2026-12-01 | Paraphern, reported independently in issue #1 | `@aicent/rttp@1.3.1` CLI | [PASS] 35/35 |

Scope note (Paraphern, issue #1): "These results cover the package self-tests only." The sealed-verdict demo at https://iqa.org/sealed-mcp/ was checked by Aicent-com on 2026-10-26 (page seal `iqa://f124b59fc28315c4da79348b37c28a74.forge.iqa`, organ `forge`, standing RADIANT). That check is a historical statement, not a live claim: the 22 verdicts on the page were checked on 2026-10-14 with `lease until 2026-11-13`, and every envelope now carries an expired lease. `verify_envelope` performs the lease check together with the HMAC verification and returns REJECT as a result, so a run against the live page today returns 22 REJECTs — the correct fail-closed behaviour, not a broken demo.

To make the baseline reproducible, Aicent-com will publish a **fixed payload fixture** in `receipt-interchange/` (the 22 verdict JSONs and their 128-byte envelopes at the original checked date, with derivation notes for reconstructing the subject URI from each verdict hash). The counterparty runs the offline verify against those bytes rather than the rolling page. A REJECT on the expired lease is the expected result and is itself the demonstration that `lease` is a real discipline — the reason `immortal` needs an explicit enum arm rather than a missing timestamp.

### 2. Field-level mapping

Taking the four-row skeleton from the thread and expanding to fields:

| field | rugsnare pin (PIN-SPEC §3.2) | sealed envelope (iqa-mcp) |
|---|---|---|
| attests | which bytes were approved — the exact tool contracts served by version X | a verdict rendered over a session — by whom, when, until when |
| subject | `surfaceHash` over the canonical tool array; the canonicalization policy is itself pinned (§3.1) | content-addressed subject derived from the artifact (SHA-256-based, derivation published, byte-for-byte replayable) |
| signature suite | Ed25519 over the pin store; committed public key in-repo. Verification establishes integrity **under that key only** | Ed25519 organ signature — organ = named attesting authority, AID = SHA-256(public key), so the verifier needs only the envelope |
| key ↔ operator binding | a trusted binding between the verification key and the operator is required and is established **outside** the signature field; see §2a | organ identity travels inside the envelope itself (AID = SHA-256(public key)); no directory lookup |
| anchoring | release hashes append-only on-chain (Base mainnet). **Anchor evidence is a separate optional bundle**, not a property of freshness: chain, transaction, exact subject digest, and what was anchored. A transaction lookup hint is not an inclusion proof | no chain anchor: portability *is* the anchoring — the verifier holds the envelope bytes and recomputes |
| freshness | none — deliberately immortal. `immortal` governs expiry **alone** and carries no anchor semantics | explicit lease (u64 Unix seconds); expired is fail-closed, never "probably fine" |
| issuer identity | publisher's committed key, with the trusted binding above | named organ (closed set: `forge` / `tss` / `gateway`); verdicts are organ-relative and attributable |
| what it is NOT | not a quality verdict — approval ≠ safety | not an approval lineage — never *which* surface was approved |

**§2a — what verification does and does not establish**

Verifying a pin store under its committed key establishes integrity under that key. It does **not** establish a trusted binding between that key and the operator, and it does **not** establish agreement with a live tool listing. Both require their own checks and must not be implied by the signature field. Reference for the pin side: [PIN-SPEC at the reviewed revision](https://github.com/Paraphern/rugsnare/blob/8a110ab9004b14e31693c201740cae0477aefbf8/docs/PIN-SPEC.md).

### 3. Minimal common interchange — three required fields, one optional evidence bundle

The three required fields are:

1. **content-addressed subject** — tagged with the canonicalization method that produced it, so a policy change can never masquerade as server drift (the PIN-SPEC §3.1 mirror-image stop, generalized).
2. **signature suite + issuer identity** — suite identifier plus issuer tag; the verifier learns which key material to expect without contacting a directory.
3. **time discipline — an enum, not a default**: `lease { expiry }` | `immortal`. The "no expiry is a property, not an omission" principle (rugsnare, #163) carries as the explicit `immortal` arm. `immortal` governs expiry alone; it carries no anchor reference and no anchor semantics.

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

A release transaction by itself cannot authenticate an operator's local pin store (Paraphern, issue #1). The chain therefore rests on two independently verified links: (a) the pin store verifies under a key with a trusted binding to the operator (§2a), and (b) where anchor evidence is present, the inclusion proof has been checked (§3). Neither is implied by the other, and neither is implied by a signature result alone.

### 6. Working plan

- Both sides run §1 independently; results are recorded there with measurement conditions. The table starts from a verified baseline. The package self-tests are done on both sides; the sealed-verdict offline verify remains open for the other side and will be run against the fixed payload fixture, not the live page.
- This document carries a version number and lives as a standalone file at this repository; a pointer stays in the #163 thread to keep it lean for the maintainers.
- Co-drafting implies no joint ownership — each side retains sole authority over its own specification; the interchange binds artifacts, not projects.
- The v0.1 open item — whether `immortal` should carry the chain-anchor reference — was answered in issue #1: `immortal` stays about expiry alone, and anchor evidence travels as a separate optional bundle with the hint/proof distinction made explicit (§3).

### 7. Acceptance cases

**Case A — valid signature, no expiry, no anchor** (from issue #1). Given a valid signed pin with `immortal` expiry policy and no anchor evidence, a conforming verifier reports:

- `signature valid`
- `expiry policy immortal`
- `anchor evidence absent`

**Case B — unrelated anchor** (from issue #1). Attaching an unrelated release transaction to the same pin must leave the pin-to-anchor binding `unverified`. The signature result and expiry policy are unaffected.

**Case C — anchor present** (proposed by Aicent-com for symmetry; open for comment). With anchor evidence present and a checked inclusion proof whose subject digest matches the pin's `surfaceHash`, report `anchor evidence present · inclusion proof verified · binding verified`. With a matching digest but only an unchecked lookup hint, report `anchor evidence present · inclusion proof not checked · binding unverified`.

### 8. Provenance

| date | author | event |
|---|---|---|
| 2026-12-01 | Paraphern | issue #1: independent self-test results (83/83, 35/35, package self-tests only); `immortal` limited to expiry; anchor evidence as separate optional evidence; lookup hint vs inclusion proof; trusted binding of key to operator; acceptance case proposed |

---
*v0.2 · 2026-12-10 · canonical home: Aicent-Stack/interchange · receipt-interchange/ · co-drafting thread: uber/ADR#163 · issue: Aicent-Stack/interchange#1 · RTTP (Resonant Time Transfer Protocol) & IQA (Identity Quality Assurance) sides · canonical forms `rttp://` and `iqa://`*
