"""Reconstruct the module selection and check printed axioms against exported terms.

No compiler is invoked. With --plan, emit a single-job command sequence for
a fresh, separately provisioned Lean 4.34.1 workspace, with Mathlib on LEAN_PATH.
"""

import argparse
import hashlib
import json
import re
import shlex
import sys
from collections import Counter
from pathlib import Path

from .source_scan import BASE, IMPORT, MATHLIB, REVISION
from .term_reference import parse_tsv

HERE = Path(__file__).parent
OUT = BASE / "artifacts/campaign57_pilot/gln_build.json"
INITIAL = (
    "GaussianModel.Varieties.Pascal.Lucas",
    "PCurvature.Statement",
    "PCurvature.ZeroEstimate.Defs",
    "GaussianModel.Foundations.PlanarCrossing.Compression.Diagonal",
    "GaussianModel.Foundations.CostComplexityMeasures.Main",
    "GaussianModel.Foundations.PlanarCrossing.Main",
    "GaussianModel.Foundations.RiemannHypothesisAndCodes",
    "GaussianModel.FiniteCovers.Entropy.FlagCalculus.Bounds",
)
BASIC = ["-DautoImplicit=false", "-Dlinter.all=false"]
FLAGS = {
    "GaussianModel": BASIC,
    "PCurvature": BASIC,
    "Functoriality": [],
    "AutomorphicForms": [
        "-DautoImplicit=false",
        "-Dlinter.unusedSectionVars=false",
        "-DmaxSynthPendingDepth=3",
    ],
    "Reciprocity": BASIC
    + [
        "-DmaxHeartbeats=4000000",
        "-DmaxSynthPendingDepth=3",
        "-DsynthInstance.maxHeartbeats=400000",
        "--tstack=400000",
    ],
    "Challenge": [],
}
ORDINARY = {"propext", "Classical.choice", "Quot.sound"}


def filename(name, ext=".lean"):
    assert (
        re.fullmatch(r"[\w.]+", name) and not name.startswith(".") and ".." not in name
    )
    return Path(name.replace(".", "/") + ext)


def selected(gln):
    local = {p.stem for p in HERE.glob("*.lean")}
    graph, paths, groups = {}, {}, {}
    manifests = {}

    def visit(name):
        top = name.partition(".")[0]
        if top in {"Mathlib", "Lean"}:
            return set()
        if name in groups:
            return groups[name]
        assert name not in graph, name
        if name in local:
            path = HERE / filename(name)
        else:
            assert top in FLAGS, name
            path = gln / filename(name)
        raw = path.read_bytes()
        imports = []
        # The local examples put imports at column zero before any comments.
        # FromResult's block comment contains a line starting with "import".
        head = re.sub(rb"/-.*?-/", b"", raw, flags=re.DOTALL) if name in local else raw
        for record in IMPORT.findall(head):
            imports.extend(
                x for x in record.decode().split("--")[0].split() if x != "all"
            )
        graph[name] = imports
        works = {name}
        for dep in imports:
            works.update(visit(dep))
        groups[name] = works
        paths[name] = path
        manifests[name] = hashlib.sha256(raw).hexdigest()
        return works

    for name in INITIAL:
        visit(name)
    assert len(paths) == 694
    for name in ("Audit", "FromResult"):
        visit(name)
    assert local <= paths.keys()
    solution = set(paths) - local - {"Challenge"}
    assert len(solution) == 710, (len(solution), sorted(local - set(paths)))
    assert not (groups["Audit"] & {"Challenge", "FromResult", "ProjectorUse"})
    assert not groups["FromResult"] & solution
    assert {k for k in local if "Challenge" in groups[k]} == {
        "FromResult",
        "ProjectorUse",
    }
    sizes = {
        k: len(v & solution) for k, v in groups.items() if k in INITIAL or k in local
    }
    manifest = {
        "revision": REVISION,
        "mathlib": MATHLIB,
        "flags": FLAGS,
        "initial": list(INITIAL),
        "solution_count": len(solution),
        "challenge_count": 1,
        "review_files": sorted(local),
        "solution_dependencies": sizes,
        "source_sha256": manifests,
        "order": list(paths),
    }
    return manifest, paths


def plan(manifest, paths):
    print("set -eu")
    print('export LEAN_PATH="$PWD:$LEAN_PATH"')
    print("export LEAN_NUM_THREADS=1")
    for n, p in paths.items():
        dest = filename(n)
        flags = [] if n in manifest["review_files"] else FLAGS[n.partition(".")[0]]
        print(shlex.join(["mkdir", "-p", str(dest.parent)]))
        print(shlex.join(["cp", "-n", str(p.absolute()), str(dest)]))
        print(shlex.join(["cmp", str(p.absolute()), str(dest)]))
        cmd = shlex.join(
            ["lean", "-j1", *flags, str(dest), "-o", str(filename(n, ".olean"))]
        )
        print(cmd + (" >audit-print.log" if n == "Audit" else ""))


def builds(manifest, lab, logs):
    for n, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((lab / filename(n)).read_bytes()).hexdigest() == digest
        o = lab / filename(n, ".olean")
        assert o.stat().st_size > 0
        if logs and n not in manifest["review_files"]:
            ok = json.loads((logs / (n + ".ok")).read_text())
            assert ok["module"] == n and ok["sha256"] == digest
            assert ok["bytes"] == o.stat().st_size
            rows = (logs / (n + ".log")).read_text().splitlines()
            if n == "Challenge":
                assert len(rows) == 516 and all(
                    "declaration uses `sorry`" in x for x in rows
                )
            else:
                assert not rows, n


def printed(log):
    names = re.findall(
        r"^#print axioms (\S+)$", (HERE / "Audit.lean").read_text(), re.MULTILINE
    )
    assert len(names) == len(set(names)) == 65
    result = {}
    for line in log.read_text().splitlines():
        m = re.fullmatch(r"'(.+)' depends on axioms: \[(.*)\]", line)
        assert m, line
        axioms = sorted(m.group(2).split(", "))
        assert set(axioms) <= ORDINARY
        result[m.group(1)] = axioms
    assert list(result) == names
    return result


def trace(tsv, expected):
    """Propagate the three axiom sets through all expression references."""
    edges, values, ids, axioms = {}, {}, {}, {}
    with tsv.open() as f:
        for i, k, n, t, v in parse_tsv(f):
            assert n not in ids and i not in edges
            ids[n] = i
            edges[i] = [*t, *v]
            if k == "axiom":
                assert n in ORDINARY
                axioms[i] = n
            values[i] = 1 << len(axioms) if k == "axiom" else 0
    assert set(axioms.values()) == ORDINARY
    base = {i: values[i] for i in axioms}
    changed = True
    while changed:
        changed = False
        for i, adj in edges.items():
            previous = y = values[i]
            for j in adj:
                y |= values[j]
            if y != previous:
                changed = True
                values[i] = y
    for n, want in expected.items():
        actual = sorted(k for j, k in axioms.items() if values[ids[n]] & base[j])
        assert actual == want, (n, actual, want)
    return len(edges)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gln", type=Path)
    parser.add_argument("--lab", type=Path)
    parser.add_argument("--logs", type=Path)
    parser.add_argument("--audit-print", type=Path)
    parser.add_argument("--audit-tsv", type=Path)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    sys.setrecursionlimit(10000)
    manifest, paths = selected(args.gln)
    if args.plan:
        plan(manifest, paths)
        return
    if args.lab:
        builds(manifest, args.lab, args.logs)
    if args.logs:
        assert args.lab
    if args.audit_print:
        manifest["axioms"] = printed(args.audit_print)
    if args.audit_tsv:
        assert args.audit_print
        manifest["audit_constants"] = trace(args.audit_tsv, manifest["axioms"])
    if args.out:
        assert args.out.resolve() != OUT.resolve() and args.audit_tsv
        args.out.write_text(
            json.dumps(manifest, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
        )
    else:
        expected = json.loads(OUT.read_bytes())
        for key in ("axioms", "audit_constants"):
            if key not in manifest:
                expected.pop(key)
        assert manifest == expected
    print(len(paths), manifest["solution_count"], len(manifest["review_files"]))
    if "axioms" in manifest:
        print(Counter(tuple(v) for v in manifest["axioms"].values()))


if __name__ == "__main__":
    main()
