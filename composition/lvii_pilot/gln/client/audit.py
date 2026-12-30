"""Reproduce the record of the number-field client checks from isolated outputs."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from ..conversion import last_ids
from ..group_ring.audit import AXIOMS, comparison, digest, names
from ..trace_export import REVISION
from . import graft as g
from . import joint, other, prepare, single

D = Path(__file__).parent
CLIENTS = {"s1": g.STEP, "g1": g.GSTEP, "qb": g.QSTEP, "tpu": g.USE, "five": None}
ALTS = {s: ("joint" if s == "five" else s + "alt") for s in CLIENTS}
REPLAYS = {"s1": "direct", "g1": "other", "qb": "single"}


def accepted(log):
    hits = re.findall(
        r"^con-leche: accepted (\d+) declarations \(--verified\)$", log, re.MULTILINE
    )
    assert len(hits) == 1
    n = int(hits[0])
    assert n > 0 and f"check done: {n} declarations" in log
    return n


def record(folder, logs, stem, checked):
    path = folder / (stem + ".ndjson")
    tsv = path.with_suffix(".tsv")
    state = names(tsv)
    pre = {
        "bytes": path.stat().st_size,
        "sha256": digest(path),
        "tsv_sha256": digest(tsv),
        "expressions": last_ids(path)[-1] + 1,
        "constants": len(state),
        "kinds": dict(Counter(state.values())),
    }
    if checked:
        log = logs / ("con" + stem + ".log")
        count = accepted(log.read_text())
        assert (
            len(state) - sum(t in ("ctors", "recs", "types") for t in state.values())
            <= count
            <= len(state)
        )
        pre["checked_records"] = count
    return pre


def changed(left, right, rows, expected):
    assert set(left) == set(rows)
    assert left.keys() - right.keys() == {
        n for n, r in rows.items() if r.other == "absent"
    }
    shared = left.keys() & right.keys()
    diff = {n: rows[n].checks() for n in shared if rows[n].checks()}
    assert diff == {s: ["body"] for s in expected}, list(diff.items())[:12]
    assert all(left[s] == right[s] == rows[s].ref == rows[s].other for s in shared)
    return {
        "common": len(shared),
        "dropped": len(left) - len(shared),
        "new": len(right) - len(shared),
        "different": sorted(diff),
        "removed_separation_steps": sorted(
            set(left.keys() - shared) & set(joint.TRIALS.values())
        ),
    }


def compare_change(folder, key):
    alt = ALTS[key]
    left = names(folder / (key + ".tsv"))
    right = names(folder / (alt + ".tsv"))
    expected = set(joint.CALLS) if key == "five" else {CLIENTS[key]}
    file = folder / (alt + ".diff.tsv")
    result = changed(left, right, comparison(file), expected)
    result["sha256"] = digest(file)
    change = json.loads((folder / (alt + ".json")).read_bytes())
    if key == "five":
        assert set(change["edits"]) == expected
        assert change["suffix_sha256"] == digest(folder / "joint.suffix")
        forbidden = {
            joint.TRIALS[k]
            for k in (
                "pair_order",
                "pair_ram",
                "one_order",
                "one_ram",
                "core",
                "sep",
                "step",
                "stepG",
                "general",
            )
        }
        forbidden.update(g.REPLACEMENTS.values())
        forbidden.add("SolubleTowers.AlgebraicTwistSeparation")
        assert not forbidden & right.keys()
        assert {rule[0] for rule in joint.RULES.values()} <= right.keys()
        result["omitted"] = sorted(forbidden)
        result["reused_expressions"] = change["edits"]
        result["delayed"] = [s for s, *_ in change["delayed"]]
    else:
        assert change["changed"] == CLIENTS[key]
        row = g.report(folder / (alt + ".ndjson"))
        assert row["closure"] == len(right)
        result["omitted"] = row["without"]
        result["reused_expressions"] = change
    return result


def reimport(folder):
    before = names(folder / "s1.tsv")
    assert before == names(folder / "rebuilt.tsv")
    match = comparison(folder / "s1-rebuilt.tsv")
    mod = comparison(folder / "s1rebuiltflags.tsv")
    assert set(match) == set(mod) == set(before)
    assert not any(m.checks() for m in mod.values())
    diff = Counter("+".join(m.checks()) or "equal" for m in match.values())
    assert set(diff) == {"body", "type", "type+body", "equal"}, diff
    return {
        "terms": len(before),
        "before_erasure": dict(diff),
        "after_erasure": {"equal": len(mod)},
    }


def generated(gln, lab):
    out = {}
    for name, mod, make in (
        ("Direct", prepare, prepare.prepare),
        ("Other", other, other.other),
        ("Single", single, single.single),
    ):
        text = make(gln)
        assert text == (lab / (name + ".lean")).read_text()
        out[name] = {
            "source": mod.SOURCE,
            "input_sha256": mod.HASH,
            "generated_sha256": hashlib.sha256(text.encode()).hexdigest(),
        }
    return out


def proofs(lab):
    out = {}
    files = list(D.glob("*.lean")) + [
        D.parent / "group_ring" / (i + ".lean")
        for i in ("MarkOne", "SingleTarget", "Wheel")
    ]
    for f in files:
        assert digest(f) == digest(lab / f.name)
        out[f.name] = digest(f)
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "logs", "lab", "gln", "out"):
        cli.add_argument(key, type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("assertions required")
    folder = args.folder
    results = {
        "revision": REVISION,
        "axioms": sorted(AXIOMS),
        "generated": generated(args.gln, args.lab),
        "proofs": proofs(args.lab),
        "reimport": reimport(folder),
        "edits": {},
        "exports": {},
    }
    for key in ("rebuilt", *CLIENTS, *ALTS.values(), *REPLAYS.values()):
        print("Checking", key, flush=True)
        results["exports"][key] = record(
            folder, args.logs, key, key not in REPLAYS.values()
        )
    for key in CLIENTS:
        results["edits"][key] = compare_change(folder, key)
    results["binary"] = {
        k: {
            "bytes": (args.lab / (k + ".bin")).stat().st_size,
            "sha256": digest(args.lab / (k + ".bin")),
        }
        for k in ("step", "g1", "qb")
    }
    args.out.write_text(
        json.dumps(results, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
    )
    print({k: v.get("checked_records") for k, v in results["exports"].items()})


if __name__ == "__main__":
    main()
