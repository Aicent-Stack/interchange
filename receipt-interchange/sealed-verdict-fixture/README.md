# Sealed-verdict payload fixture (22 verdicts)

A frozen copy of the payload published at `https://iqa.org/sealed-mcp/` on 2026-12-10, used as the reproducible baseline for §1 of [`mapping-v0.2.md`](../mapping-v0.2.md). The live page rolls; this directory does not.

## Contents

- `sealed-verdicts.json` — 22 records; each has `verdict`, `subject_uri`, and an Ed25519 attestation envelope. SHA-256: `7c561d29a22bf7b155225e3560de09e7e9898cbec3d019d92ca27fbfdff6631c`.
- `verify.py` — byte-level replay. Run it with `iqa-org[ed25519]==1.3.2` installed.

## Derivation

For each record, the subject URI is reconstructed from the verdict bytes, not copied from the page:

```
vb   = json.dumps(verdict, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
subj = 'iqa://' + sha256(vb).hexdigest()[:32] + '.forge.iqa'
```

`verify.py` asserts `subj == record.subject_uri` for all 22 records, then runs the two verification modes defined by the reference implementation.

## Freshness surfaces

`iqa-org[ed25519]==1.3.2` exposes two different verification surfaces. They must not be conflated:

The Python `iqa/attest.py` is byte-identical between 1.3.1 and 1.3.2; the AE-128 surface differs only in the normative reference cited in its module docstring. The behavior below is unchanged from 1.3.1.

- `iqa.attest.verify_attestation(..., check_freshness=False)` verifies the Ed25519 attestation, structural rules and subject binding; it does not evaluate any clock. Expected: **22 PASS**.
- `iqa.attest.verify_attestation(..., check_freshness=True)` adds the envelope replay-window check `abs(now - envelope.ts) <= MAX_CLOCK_SKEW` (120s). It compares `envelope.ts` with the verifier clock only; it does not parse or evaluate `verdict.lease_until`. At the present wall clock the 22 records REJECT because their envelope timestamps are far outside the 120s replay window.

`verdict.lease_until` is a date-level consumer-layer lease inside the verdict bytes. Its integrity is bound through `subject_uri`, but `verify_attestation` does not check it against a clock. The AE-128 frame API is a separate surface: `iqa.envelope.verify(frame, key, now=..., check_lease=True)` checks the frame's embedded u64 `lease_expiry` with an inclusive boundary; `check_lease=False` is the archival mode.

The REJECT results below are intended fail-closed outcomes, but they demonstrate envelope replay-window discipline, not a `verdict.lease_until` boundary check. A verdict-aware lease check belongs to the consumer layer unless a separate checker is introduced.

## Reference check run (2026-12-10)

```
records                 : 22
subject URI match       : 22 / 22
integrity PASS          : 22 / 22  (script label: Attestation integrity PASS (no freshness); check_freshness=False)
replay-window REJECT    : 22 / 22  (check_freshness=True)
sample reason           : timestamp skew too large (4903337s > 120s) - replay?
```
