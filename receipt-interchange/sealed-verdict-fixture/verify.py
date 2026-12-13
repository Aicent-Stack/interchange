import hashlib
import json
from pathlib import Path

from iqa import attest

RECORDS = json.loads(Path(__file__).with_name("sealed-verdicts.json").read_text(encoding="utf-8"))


def subject_of(verdict):
    vb = json.dumps(verdict, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return "iqa://" + hashlib.sha256(vb).hexdigest()[:32] + ".forge.iqa"


def main():
    assert len(RECORDS) == 22, f"expected 22 records, got {len(RECORDS)}"

    subject_matches = 0
    integrity_passes = 0
    freshness_rejects = 0

    for record in RECORDS:
        subject = subject_of(record["verdict"])
        assert subject == record["subject_uri"], f"subject mismatch: {subject} != {record['subject_uri']}"
        subject_matches += 1

        no_freshness = attest.verify_attestation(
            record["envelope"], expected_subject_uri=subject, check_freshness=False
        )
        assert no_freshness[0], f"Attestation integrity failed: {record['verdict']['server']}"
        integrity_passes += 1

        with_freshness = attest.verify_attestation(
            record["envelope"], expected_subject_uri=subject, check_freshness=True
        )
        assert not with_freshness[0], f"unexpected freshness PASS: {record['verdict']['server']}"
        freshness_rejects += 1

    print(f"records                 : {len(RECORDS)}")
    print(f"subject URI match       : {subject_matches} / {len(RECORDS)}")
    print(f"Attestation integrity PASS (no freshness): {integrity_passes} / {len(RECORDS)}")
    print(f"freshness REJECT        : {freshness_rejects} / {len(RECORDS)}")


if __name__ == "__main__":
    main()
