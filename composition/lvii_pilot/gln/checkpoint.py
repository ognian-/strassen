"""Read the preserved LVII review outputs without claiming a fresh kernel run.

This is a dated receipt, not a validator for an arbitrary later build. The full
readers in checks.py and client/audit.py need completed checker runs.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

from .client import audit
from .group_ring.audit import AXIOMS, comparison, digest, names
from .trace_export import ARCHIVE, REVISION

HERE = Path(__file__).parent
LOGS = {
    "Support": 2,
    "Union": 2,
    "Hull": 2,
    "Jacobian": 2,
    "Roots": 4,
    "PolarCounts": 2,
    "Consequences": 2,
    "PeriodUse": 2,
    "PeriodSlope": 2,
    "IntegralActions": 2,
    "Direct": 7,
    "Other": 1,
    "Single": 6,
}
PASSED = ("audit", "riem_public", "one", "sample", "rebuilt", "s1", "s1alt", "g1alt")
INTERRUPTED = ("both", "realperiod", "tpu", "tpualt", "g1", "qb", "five")
PRUNING = ("qbalt", "joint", "intersection")


def axioms(log):
    assert "error:" not in log
    rows = re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]$", log, re.MULTILINE)
    assert rows and len({name for name, _ in rows}) == len(rows)
    out = {}
    for name, s in rows:
        called = set(s.split(", "))
        assert called <= AXIOMS | {"sorryAx"}
        out[name] = sorted(called)
    return out


def verdict(key, log):
    if key in ("one", "sample"):
        n = 10394 if key == "one" else 10500
        assert (
            log.splitlines()[-1] == f"con-leche: accepted {n} declarations (--verified)"
        )
        return {"outcome": "accepted", "records": n}
    if key in PASSED:
        return {"outcome": "accepted", "records": audit.accepted(log)}
    if key == "pro":
        expected = "con-leche: accepted 75777 declarations, 94 axioms justified by the solution /lab/pick.ndjson (75414 declarations accepted) (--verified)"
        assert expected in log.splitlines()
        assert (
            len(
                set(
                    re.findall(
                        r"^con-leche: theorem (.*) justified by the solution$",
                        log,
                        re.MULTILINE,
                    )
                )
            )
            == 94
        )
        return {
            "outcome": "accepted",
            "records": 75777,
            "justified": 94,
            "solution_records": 75414,
        }
    assert "con-leche: accepted" not in log
    if key == "bad":
        failure = "type mismatch in theorem LVIITypeCheck17Forward"
        assert "con-leche: invalid: " + failure in log and "(--verified)" in log
        return {"outcome": "rejected control", "reason": failure}
    assert key in INTERRUPTED and "con-leche: invalid" not in log
    matches = re.findall(r"^con-leche: check (\d+) \((\d+)%\)", log, re.MULTILINE)
    assert matches
    return {"outcome": "interrupted", "last_report": int(matches[-1][0])}


def run(folder, logs, gln):
    lab = folder / "lab"
    inputs = audit.generated(gln, lab)
    lean = {}
    for name, trial in LOGS.items():
        path = logs / (name.lower() + str(trial) + ".log")
        results = axioms(path.read_text())
        source = lab / (name + ".lean")
        if name not in inputs:
            assert digest(source) == digest(HERE / "lattice" / source.name)
        assert len(results) == sum(
            line.startswith("#print axioms ")
            for line in source.read_text().splitlines()
        )
        lean[name] = {
            "source_sha256": digest(source),
            "log": path.name,
            "log_sha256": digest(path),
            "dependencies": results,
        }
    checks = {}
    for key in (*PASSED, *INTERRUPTED, "pro", "bad"):
        file = logs / ("con" + key + ".log")
        checks[key] = {
            "log": file.name,
            "log_sha256": digest(file),
            **verdict(key, file.read_text()),
        }
    changes = {}
    for key in ("s1", "g1"):
        diff = folder / (key + "alt.diff.tsv")
        left, right = [names(folder / (key + s + ".tsv")) for s in ("", "alt")]
        edit = json.loads((folder / (key + "alt.json")).read_text())
        assert edit["changed"] == audit.CLIENTS[key]
        changes[key] = {
            "old_names": len(left),
            "new_names": len(right),
            "diff_sha256": digest(diff),
            "reused_type": edit["reused_type"],
            **audit.changed(left, right, comparison(diff), {audit.CLIENTS[key]}),
        }
    for key in PRUNING:
        assert (folder / (key + ".keep")).stat().st_size > 0
        assert not (folder / (key + ".ndjson")).exists()
    return {
        "revision": REVISION,
        "checkpoint": "2026-12-30 09:31 UTC",
        "checker_logs": checks,
        "elaboration": lean,
        "edited": changes,
        "generators": inputs,
        "client_sources": audit.proofs(lab),
        "interrupted_pruning": list(PRUNING),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "logs", "gln"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    data = (
        json.dumps(run(args.folder, args.logs, args.gln), sort_keys=True, indent=2)
        + "\n"
    ).encode()
    if args.write:
        args.write.write_bytes(data)
    else:
        assert data == (ARCHIVE / "gln_checkpoint.json").read_bytes()
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
