# pin-envelope-interchange

Field-level mapping between **rugsnare pins** (PIN-SPEC §3.2, release-time approval attestation) and **IQA sealed envelopes** (iqa-mcp, runtime verdict attestation), working toward a minimal common interchange for receipt formats.

## Status

- **Current version:** v0.2 — draft for co-editing
- **Co-drafting thread:** [uber/ADR#163](https://github.com/uber/ADR/issues/163) (discussion) · [issue #1](https://github.com/Aicent-Stack/interchange/issues/1) (feedback) · this folder (canonical versioning, PRs welcome)
- **Principle:** co-drafting implies no joint ownership — each side retains sole authority over its own specification; the interchange binds artifacts, not projects.

## Documents

- [`mapping-v0.2.md`](mapping-v0.2.md) — field mapping, verified baseline, minimal interchange proposal, boundaries, chaining story, acceptance cases, working plan.
- [`mapping-v0.1.md`](mapping-v0.1.md) — previous version, retained for reference.

## Provenance

- [`PROVENANCE.md`](PROVENANCE.md) — the #163 / issue #1 timeline this draft descends from, and the verification log.

## Verification

Everything on the IQA side is offline-verifiable today:

```
pip install "rttp[ed25519]==1.3.1" && python -m rttp.selftest   # [PASS] 83/83
npx -y @aicent/rttp@1.3.1                                        # [PASS] 35/35
```

A frozen 22-verdict payload and its replay script are in [`sealed-verdict-fixture/`](sealed-verdict-fixture/). The original leases expired on 2026-11-13; a freshness-checked run returns 22 REJECTs by design — see the fixture README.

Once the field table stabilizes, each version of the mapping document will be sealed per the IQA release discipline (dual address `rttp://…` / `iqa://…`) and recorded in the release-attestations bundles.

## Contributing

PRs welcome. Commits must carry `Signed-off-by` (DCO). Discussion may continue either in the #163 thread or here via issues — this folder is the authoritative version.

## License

Apache-2.0
