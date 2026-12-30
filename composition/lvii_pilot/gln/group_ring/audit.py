"""Audit the proof alternative, the unchanged theorem boundary and the kernel logs."""

import argparse
import hashlib
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

from ..conversion import Trees
from ..trace_export import REVISION
from ..type_alignment import read_match
from .join import CLAIM
from .prepare import HASH, SOURCE

HEAD = "SolubleTowers.GroupRingCancellation."
R = HEAD + "Readings."
PROPOSITION = "SolubleTowers.AlgebraicTwistSeparation"
AXIOMS = {"Classical.choice", "Quot.sound", "propext"}


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def names(path):
    out = {}
    with path.open() as f:
        for row in f:
            _i, k, n, *_ = row.rstrip("\n").split("\t")
            assert n not in out
            out[n] = k
    assert {n for n, k in out.items() if k == "axiom"} == AXIOMS
    return out


def comparison(path):
    with path.open() as f:
        return read_match(f)


def compare_trees(folder):
    """Check all paired expression trees again. Only binder visibility is erased."""
    t = Trees()
    left = t.read(folder / "twist.ndjson")
    right = t.read(folder / "twist-public.ndjson")
    m = comparison(folder / "twist-compare.tsv")
    assert set(left) == set(right) == set(m)

    @lru_cache(None)
    def same(i, j):
        if i == j:
            return True
        x, y = t.nodes[i], t.nodes[j]
        if x[0] != y[0]:
            return False
        if x[0] in ("lam", "forallE"):
            return same(x[2], y[2]) and same(x[3], y[3])
        if x[0] == "app":
            return same(x[1], y[1]) and same(x[2], y[2])
        if x[0] == "letE":
            return x[1] == y[1] and all(
                same(a, b) for a, b in zip(x[2:], y[2:], strict=True)
            )
        if x[0] == "proj":
            return x[1:3] == y[1:3] and same(x[3], y[3])
        return False

    diff = {}
    for n, (p, a, b) in left.items():
        P, A, B = right[n]
        r = m[n]
        assert p == P and r.params == "1" and r.ref == r.other
        assert (r.typ == "1") == (a == A)
        assert (r.val != "0") == (b == B)
        assert same(a, A) and same(b, B), n
        if r.checks():
            assert not n.startswith("SolubleTowers.")
            diff[n] = r.checks()
    assert len(diff) == 17
    return {"paired": len(m), "exact": len(m) - len(diff), "binder_info_only": diff}


def evidence(j, h):
    assert (
        digest(j / "twist.ndjson")
        == "9e5ce5da10084df40d5d9924c1f42c90dee025f87f32d3a185972ced4de3afe5"
    )
    assert (
        digest(j / "twist-public.ndjson")
        == "226f32e4130d0e6805ebff7afa5aef9fce52f58840f7f53b1985233d1b4bd881"
    )
    logs = {
        "twist-public": "pubtwist",
        "strength": "strength",
        "replacement": "replacement",
        "axis": "axis",
        "applied": "applied",
    }
    tables = {k: names(j / (k + ".tsv")) for k in logs}
    tables["twist"] = names(j / "twist.tsv")
    assert tables["twist"] == tables["twist-public"] == names(j / "twist.keep")
    assert tables["replacement"] == tables["applied"] == names(j / "joined.keep")
    assert tables["axis"] == names(j / "axis.keep")
    cases = {}
    for key in ["twist", *logs]:
        raw = j / (key + ".ndjson")
        d = {
            "sha256": digest(raw),
            "bytes": raw.stat().st_size,
            "tsv_sha256": digest(j / (key + ".tsv")),
            "names": len(tables[key]),
            "kinds": dict(Counter(tables[key].values())),
        }
        if key in logs:
            log = (h / ("con" + logs[key] + ".log")).read_text()
            matches = re.findall(
                r"^con-leche: accepted (\d+) declarations \(--verified\)$",
                log,
                re.MULTILINE,
            )
            assert len(matches) == 1
            d["kernel_records"] = int(matches[0])
        cases[key] = d
    keep = {
        k: names(j / (k + ".keep")) for k in ("alt", "assembly", "strongfull", "axis")
    }
    assert tables["replacement"] == {**keep["alt"], CLAIM: "thm"}
    for record in keep.values():
        assert CLAIM not in record
        assert not any(n.startswith(HEAD + "SeparationHypotheses₂") for n in record)
        assert {
            R + x
            for x in ["coefficient", "primitive", "split", "assembly", "PairwiseFresh"]
        } <= record.keys()
    assert R + "LocalPowers" not in keep["assembly"]
    assert R + "LocalPowers" not in keep["axis"]
    assert R + "axis_target" in keep["axis"] and "LVII.Twists.three" in keep["axis"]
    assert R + "LocalPowers" in keep["strongfull"] and R + "full" in keep["strongfull"]
    assert PROPOSITION in keep["alt"]
    assert all(not m.checks() for m in comparison(j / "strength-match.tsv").values())
    shared = {}
    for k in ("replacement-match", "applied-public", "applied-replacement"):
        matched = comparison(j / (k + ".tsv"))
        issue = {
            n: m.checks()
            for n, m in matched.items()
            if m.other != "absent" and m.checks()
        }
        if k != "applied-replacement":
            assert issue == {CLAIM: ["body"]}, issue
            assert not matched[PROPOSITION].checks()
        else:
            assert not matched[CLAIM].checks()
            assert not any(n.startswith(("SolubleTowers.", "LVII.")) for n in issue)
        shared[k] = {
            "census": dict(
                Counter("+".join(m.checks()) or "match" for m in matched.values())
            ),
            "discrepancies": issue,
            "sha256": digest(j / (k + ".tsv")),
        }
    # This record describes the first separation proof and its checks.
    # The later one-variable developments are audited with their clients.
    modules = (
        "Axis Check Cocycle Identify LocalOrder Moments PowerPanel Separate "
        "Split Substitute Target Three"
    )
    source = {
        f.name: digest(f)
        for f in (Path(__file__).with_name(k + ".lean") for k in modules.split())
    }
    for file, sha in source.items():
        assert sha == digest(j / "lab" / file)
    cut = {
        k: digest(j / "lab" / (k + ".lean"))
        for k in [
            "OriginalClaim",
            "OriginalProof",
            "Readings",
            "TwistPrefix",
            "LinearKey",
        ]
    }
    return {
        "revision": REVISION,
        "path": SOURCE,
        "source_sha256": HASH,
        "proofs": source,
        "generated": cut,
        "claims": sorted(AXIOMS),
        "exports": cases,
        "closures": {k: len(v) for k, v in keep.items()},
        "comparisons": shared,
        "original": compare_trees(j),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "logs", "out"):
        p.add_argument(key, type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    result = evidence(args.folder, args.logs)
    args.out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    print({k: x.get("kernel_records") for k, x in result["exports"].items()})
    print(result["closures"])
