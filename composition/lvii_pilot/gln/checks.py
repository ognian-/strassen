"""Record the isolated kernel trials on the exact exports and checker logs.

The logs record the outcome of the check. They are not substitutes for the
proofs. Rebuild the exports and rerun the checker as in reproduce.md.
"""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from .conversion import last_ids
from .group_ring.audit import AXIOMS, comparison, digest
from .trace_export import REVISION

CHECKER = "4f427da707e247bb9fc63e67ec92fdde3dd73a172d3945af84bec56485324f06"
SUCCESS = re.compile(
    r"con-leche: accepted (\d+) declarations, (\d+) axioms justified by the solution "
    r"(.+?) \((\d+) declarations accepted\) \(--verified\)"
)
PLAIN = {"sample": 10500, "one": 10394, "audit": 112619, "riem_pub": 109505}
PAIRS = {
    "pro": ("project", "pick", 75777, 75414, 94),
    "both": ("panel", "both", 114424, 386044, 493),
}
SOURCES = {
    "one": "ck/one.ndjson",
    "pick": "ck/pick.ndjson",
    "panel": "ck/panelbridged.ndjson",
    "both": "ck/bothbridged.ndjson",
    "core": "ck/bad.ndjson",
}
SUFFIX = {"panel": "panel.bridge", "both": "both.bridge", "core": "core.bad"}


def accepted(log):
    """Require the final verdict and a complete list, without repetitions."""
    line, *more = [s for s in log.splitlines() if s.startswith("con-leche: accepted")]
    assert not more
    m = SUCCESS.fullmatch(line)
    assert m, line
    spec, count, filename, proof = m.groups()
    assert filename.endswith(".ndjson")
    done = re.findall(
        r"^con-leche: check done: (\d+) declarations\b", log, re.MULTILINE
    )
    assert done == [proof, spec]
    justified = re.findall(
        r"^con-leche: theorem (.+) justified by the solution$", log, re.MULTILINE
    )
    assert len(set(justified)) == len(justified) == int(count)
    return int(spec), int(proof), set(justified)


def accepted_plain(log):
    verdicts = re.findall(r"^con-leche: accepted (.*)$", log, re.MULTILINE)
    assert len(verdicts) == 1
    m = re.fullmatch(r"(\d+) declarations \(--verified\)", verdicts[0])
    assert m
    return int(m[1])


def rejected(log):
    assert "con-leche: accepted" not in log
    assert "checking: 179968 declarations" in log
    key = "LVIITypeCheck17Forward"
    assert key in log
    return key


def inventory(rows, allow_admissions=False):
    """Read direct references to sorryAx in values and types."""
    kinds = Counter()
    axioms = set()
    seen = set()
    holes = set()
    sorry = None
    for line in rows:
        number, kind, name, t, v = line.rstrip("\n").split("\t")
        assert name not in seen
        seen.add(name)
        kinds[kind] += 1
        if kind == "axiom":
            axioms.add(name)
            if name == "sorryAx":
                sorry = number
        if sorry and (sorry in t.split(",") or sorry in v.split(",")):
            holes.add(name)
    assert axioms == (AXIOMS | {"sorryAx"} if allow_admissions else AXIOMS)
    return (
        {
            "constants": sum(kinds.values()),
            "by_kind": dict(kinds),
            "axioms": sorted(axioms),
            "direct_admissions": len(holes),
        },
        holes,
        seen,
    )


def check_suffix(file, path, data):
    assert digest(path) == data["sha256"]
    assert data["checks"] == data["readback"] == 58
    assert list(last_ids(file)) == data["new_max"]
    with file.open("rb") as f:
        f.seek(-path.stat().st_size, 2)
        assert f.read() == path.read_bytes()


def record(folder, stem, conversion):
    f = folder / SOURCES.get(stem, stem + ".ndjson")
    tsv = folder / (stem + ".tsv")
    with tsv.open() as stream:
        result, admitted, seen = inventory(stream, stem in ("project", "panel"))
    result.update(
        bytes=f.stat().st_size,
        sha256=digest(f),
        expressions=last_ids(f)[2] + 1,
        tsv_sha256=digest(tsv),
    )
    if stem in SUFFIX:
        s = SUFFIX[stem]
        meta = conversion[s]
        check_suffix(f, folder / s, meta)
        result["suffix_sha256"] = meta["sha256"]
        result["constants"] += 58
        result["by_kind"]["thm"] += 58
        result["extra_theorems"] = 58
    return result, admitted, seen


def compare_rh(folder):
    """The two independent term compiles before and after binder erasure."""
    exact = comparison(folder / "riem_cmp.tsv")
    erased = comparison(folder / "riem_flags.tsv")
    assert set(exact) == set(erased)
    assert all(v.ref == v.other and not v.checks() for v in erased.values())
    diff = sum(bool(v.checks()) for v in exact.values())
    assert len(exact) == 112923 and diff == 751
    return {
        "constants": len(exact),
        "equal_without_ignoring_binder_info": len(exact) - diff,
        "equal_ignoring_binder_info": len(erased),
        "with_visibility_sha256": digest(folder / "riem_cmp.tsv"),
        "without_visibility_sha256": digest(folder / "riem_flags.tsv"),
    }


def audit(folder, logs, checker, data, bad):
    assert digest(checker) == CHECKER
    assert data["public"] == bad["public"] and len(data["public"]) == 29
    conversion = {**data["generated"], **bad["generated"]}
    records = {}
    out = {
        "revision": REVISION,
        "checker_sha256": CHECKER,
        "exports": records,
        "comparisons": {},
    }

    def read(stem, label):
        print(stem, flush=True)
        status, admitted, seen = record(folder, stem, conversion)
        status["purpose"] = label
        records[stem] = status
        return admitted, seen

    for stem, n in PLAIN.items():
        log = logs / ("con" + ("riem_public" if stem == "riem_pub" else stem) + ".log")
        assert accepted_plain(log.read_text()) == n
        read(stem, "verified")
        records[stem]["accepted_records"] = n
    _, local = read("riem_local", "comparison")
    assert "GaussianFoundations.Main.riemann" in local
    assert (
        records["riem_local"]["expressions"]
        == records["riem_pub"]["expressions"]
        == 22927371
    )
    out["ordinary_rh"] = compare_rh(folder)
    for label, (spec, sol, n, m, k) in PAIRS.items():
        log = (logs / ("con" + label + ".log")).read_text()
        x, y, names = accepted(log)
        assert (n, m, k) == (x, y, len(names))
        holes, _ = read(spec, "comparison input")
        _, seen = read(sol, "verified solution")
        assert holes == names and holes <= seen
        records[spec]["accepted_records"] = n
        records[sol]["accepted_records"] = m
        subset = [s for s in data["public"] if s in holes]
        assert len(subset) == (6 if label == "both" else 0)
        out["comparisons"][label] = {
            "specification": spec,
            "solution": sol,
            "justified": k,
            "names_sha256": hashlib.sha256(
                "".join(s + "\n" for s in sorted(holes)).encode()
            ).hexdigest(),
            "public_holes": subset,
        }
    failure = rejected((logs / "conbad.log").read_text())
    read("core", "corrupt input")
    records["core"]["rejected_at"] = failure
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "logs", "checker", "conversion", "bad", "out"):
        cli.add_argument(name, type=Path)
    if not __debug__:
        cli.error("assertions required")
    a = cli.parse_args()
    state = audit(
        a.folder,
        a.logs,
        a.checker,
        json.loads(a.conversion.read_bytes()),
        json.loads(a.bad.read_bytes()),
    )
    a.out.write_text(
        json.dumps(state, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    )
