# Sealed-verdict payload fixture (22 verdicts)

A frozen copy of the payload published at `https://iqa.org/sealed-mcp/` on 2026-12-10, used as the reproducible baseline for §1 of [`mapping-v0.2.md`](../mapping-v0.2.md). The live page rolls; this directory does not.

## Contents

- `sealed-verdicts.json` — 22 records; each has `verdict`, `subject_uri`, and a 128-byte AE-128 `envelope` (Ed25519, organ `forge`, standing `radiant`). SHA-256: `7c561d29a22bf7b155225e3560de09e7e9898cbec3d019d92ca27fbfdff6631c`.
- `verify.py` — byte-level replay. Run it with `iqa-org[ed25519]==1.3.1` installed.

## Derivation

For each record, the subject URI is reconstructed from the verdict bytes, not copied from the page:

```
vb   = json.dumps(verdict, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
subj = 'iqa://' + sha256(vb).hexdigest()[:32] + '.forge.iqa'
```

`verify.py` asserts `subj == record.subject_uri` for all 22 records, then runs the two verification modes defined by the reference implementation:

- `check_freshness=False` — HMAC/Ed25519 over the whole frame and subject binding. Expected: **22 PASS**.
- `check_freshness=True` — adds the lease check. Expected: **22 REJECT**, because all 22 verdicts were checked on 2026-10-14 with `lease_until = 2026-11-13`.

The REJECT is the intended fail-closed result, not a broken fixture. It is the concrete demonstration that `lease` is a real discipline and why `immortal` must be an explicit enum arm rather than an absent timestamp.

## Reference check run (2026-12-10)

```
records                 : 22
subject URI match       : 22 / 22
HMAC pass (no freshness): 22 / 22
freshness REJECT        : 22 / 22
sample reason           : timestamp skew too large (4903337s > 120s) - replay?
```
