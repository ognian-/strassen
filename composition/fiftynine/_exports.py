"""Verify the LIX continuation of seven interrupted GL_n export jobs.

Build the manifest from the large exports and the frozen input tables with
--source, then check fresh logs separately. Log evidence has no role in the
mathematical archive or in the external formalization's source files.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

from ..lvii_pilot.gln import checks
from ..lvii_pilot.gln.client import audit, graft
from ..lvii_pilot.gln.lattice import period

ROOT = Path(__file__).resolve().parents[2] / "artifacts"
OLD = ROOT / "campaign57_pilot"
OUT = ROOT / "campaign59_verification" / "gln"
PLAIN = {
    "g1": (120582, {graft.GSTEP}),
    "qb": (126655, {graft.QSTEP}),
    "realperiod": (67218, period.ENDS | {period.ROOT}),
    "tpu": (372819, {graft.ROOT, graft.USE, graft.STEP}),
    "tpualt": (372834, {graft.ROOT, graft.USE, graft.REDUCED, graft.SMALL}),
    "five": (378971, set(audit.joint.CALLS)),
}
JOBS = (*PLAIN, "both")


def load(path):
    return json.loads(path.read_bytes())


def manifest(folder):
    frozen = load(OLD / "gln_checkpoint.json")
    assert frozen["revision"] == checks.REVISION
    control = frozen["checker_logs"]["bad"]
    old = folder / "review-notes/verification" / control["log"]
    assert checks.digest(old) == control["log_sha256"]
    assert checks.rejected(old.read_text()) == "LVIITypeCheck17Forward"
    checker = folder / "lean-4.37.0-rc2-linux/bin/con-leche"
    assert checks.digest(checker) == checks.CHECKER
    conversions = load(OLD / "gln_conversion.json")
    result = {
        "revision": checks.REVISION,
        "checker_sha256": checks.CHECKER,
        "frozen_rejection": control,
        "inputs": {},
    }
    for stem in (*PLAIN, "panel", "both"):
        # The unbridged TSV inventory for these two files is supplemented
        # by a byte comparison of each of the 58 appended declarations.
        if stem in PLAIN:
            assert (folder / f"{stem}.ndjson").samefile(
                folder / "ck" / f"{stem}.ndjson"
            )
        print("inventory", stem, flush=True)
        row, holes, seen = checks.record(folder, stem, conversions["generated"])
        if stem in PLAIN:
            _, required = PLAIN[stem]
            assert required <= seen and not holes
            row["required"] = sorted(required)
        elif stem == "panel":
            expected = holes
            assert len(expected) == 493
            result["justifications"] = sorted(expected)
            result["public"] = sorted(expected.intersection(conversions["public"]))
            assert len(result["public"]) == 6
        else:
            assert expected <= seen and not holes
        result["inputs"][stem] = row
    return result


def verdict(name, log, evidence):
    """No prefix, failed attempt, repeated verdict or wrong obligation is enough."""
    assert name in JOBS
    assert "con-leche: invalid:" not in log
    assert "con-leche: error:" not in log
    headings = re.findall(r"^con-leche: reading (.*)$", log, re.MULTILINE)
    read = [Path(s).name for s in headings]
    if name == "both":
        assert read == ["panelbridged.ndjson", "bothbridged.ndjson"]
        challenge, solution, justified = checks.accepted(log)
        assert sorted(justified) == evidence["justifications"]
        assert (challenge, solution, len(justified)) == checks.PAIRS["both"][2:]
        return {
            "specification": challenge,
            "solution": solution,
            "justified": len(justified),
        }
    assert read == [f"{name}.ndjson"]
    count = audit.accepted(log)
    assert count == PLAIN[name][0]
    done = re.findall(
        r"^con-leche: check done: (\d+) declarations\b", log, re.MULTILINE
    )
    assert done == [str(count)]
    return {"accepted": count}


def verify(folder):
    evidence = load(folder / "exports.json")
    frozen = load(OLD / "gln_checkpoint.json")["checker_logs"]
    assert {k for k, v in frozen.items() if v["outcome"] == "interrupted"} == set(JOBS)
    assert evidence["checker_sha256"] == checks.CHECKER
    assert evidence["frozen_rejection"] == frozen["bad"]
    reports = {}
    for key in JOBS:
        path = folder / f"{key}.txt"
        data = path.read_bytes()
        reports[key] = {
            "sha256": hashlib.sha256(data).hexdigest(),
            "old_stop": frozen[key]["last_report"],
            **verdict(key, data.decode(), evidence),
        }
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--logs", type=Path, default=OUT)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("enable Python assertions")
    result = manifest(args.source) if args.source else verify(args.logs)
    filename = "exports.json" if args.source else "verdicts.json"
    if args.out:
        args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    else:
        assert result == load(args.logs / filename)
        print("verified", filename)


if __name__ == "__main__":
    main()
