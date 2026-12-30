"""Reproduce the gln source and recorded-target census without running gln.

The import and token passes are lexical. The separate term reader is
authoritative about occurrences in the exported expressions. Nothing in
this program is a substitute for kernel checking.
"""

import argparse
import hashlib
import json
import re
import subprocess
import tomllib
from collections import Counter, deque
from pathlib import Path

REVISION = "9924a353b78b2920c20fdf585ae0e302d6206451"
MATHLIB = "d13f23b723b8a846827a245b89c10fc7d3f11612"
BASE = Path(__file__).resolve().parents[3]
RESULT = BASE / "artifacts/campaign57_pilot/gln_sources.json"
IMPORT = re.compile(
    rb"(?m)^[ \t]*(?:(?:public|meta|private|all) +)*import[ \t]+([^\r\n]+)"
)
# Count literal whole words before inspecting elaborated declarations.
SCAN = re.compile(
    rb"\b(?:sorryAx|sorry|admit|axiom|unsafe|partial|implemented_by|extern|run_cmd|native_decide|ofReduceBool|ofReduceNat|trustCompiler|strassen|poly_complex|milanov)\b",
    re.IGNORECASE,
)
FIXTURE = (
    "Challenge.lean",
    "comparator.json",
    "lakefile.toml",
    "lake-manifest.json",
    "lean-toolchain",
    "Results/All.lean",
    "Results/Main.lean",
    "Results/Definitions.lean",
    "Results/Beyond.lean",
)
COST = "GaussianModel.Foundations.CostComplexityMeasures.Main"
ENT = "GaussianModel.FiniteCovers.Entropy.FlagCalculus.Bounds"
RH = "GaussianModel.Foundations.RiemannHypothesisAndCodes"
CROSS = "GaussianModel.Foundations.PlanarCrossing.Main"
TARGETS = [
    "Results.All",
    "Results.Main",
    "Results.Definitions",
    "Results.Beyond",
    RH,
    ENT,
    COST,
    CROSS,
    "PCurvature.Main",
    "AnabelianGeometry.SectionConjecture.Statement.Main",
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def inspect_targets(root):
    f = {file: (root / file).read_bytes() for file in FIXTURE}
    comp = json.loads(f["comparator.json"])
    assert (
        comp["challenge_module"] == "Challenge"
        and comp["solution_module"] == "Results.All"
    )
    assert set(comp["permitted_axioms"]) == {
        "Classical.choice",
        "Quot.sound",
        "propext",
    }
    names = comp.pop("theorem_names")
    assert len(set(names)) == len(names) == 3858
    generated = sum(bool(re.search(r"\._proof_\d+$", n)) for n in names)
    assert generated == 3337
    a = f["Challenge.lean"].decode()
    expected = a[
        a.rindex("namespace Results", 0, a.rindex("theorem words : MainClauses.")) :
    ]
    results = {}
    for file in (
        "Results/Main.lean",
        "Results/Definitions.lean",
        "Results/Beyond.lean",
    ):
        s = f[file].decode()
        for m in re.finditer(r"^theorem (\w+)\b(.*?) :=", s, re.DOTALL | re.MULTILINE):
            n, typ = m.groups()
            b = re.search(
                r"^theorem " + n + r"\b(.*?) := sorry",
                expected,
                re.DOTALL | re.MULTILINE,
            )
            assert b and b.group(1).split() == typ.split(), (file, n)
            results[f"Results.{n}"] = {
                "solution": file,
                "line": s[: m.start()].count("\n") + 1,
                "target": a[: len(a) - len(expected) + b.start()].count("\n") + 1,
                "type_sha256_collapsed_space": sha(" ".join(typ.split()).encode()),
                "reuses_public_types": re.findall(r"type_of% @(\w+)", typ),
            }
    assert list(results) == names[:29]
    assert sum(bool(r["reuses_public_types"]) for r in results.values()) == 5
    cfg = tomllib.loads(f["lakefile.toml"].decode())
    packages = json.loads(f["lake-manifest.json"])["packages"]
    assert [s["name"] for s in cfg["require"]] == ["mathlib"]
    assert cfg["require"][0]["rev"] == MATHLIB
    assert [p["rev"] for p in packages if p["name"] == "mathlib"] == [MATHLIB]
    assert all(p["type"] == "git" for p in packages)
    return {
        "config": comp,
        "files": {k: sha(v) for k, v in f.items()},
        "toolchain": f["lean-toolchain"].decode().strip(),
        "packages": {p["name"]: [p["url"], p["rev"]] for p in packages},
        "comparison_names": len(names),
        "generated_proof_names": generated,
        "public": results,
        "other_auxiliary": len(names) - len(results) - generated,
    }


def external(root, record, header):
    log = (record / "check-gln/Results-con-leche-compare/log").read_bytes()
    diff = (record / "build-gln3/final/patch/patch.diff").read_bytes()
    w = re.findall(
        r"^con-leche: theorem (.*?) justified by the solution$",
        log.decode(),
        flags=re.MULTILINE,
    )
    full = json.loads((root / "comparator.json").read_bytes())["theorem_names"]
    named = [s for s in full if s not in w and "._proof_" not in s]
    assert len(set(w)) == len(w) == 516 and set(w) <= set(full)
    assert set(header["public"]) <= set(w)
    assert len(named) == 5 and b"Results-con-leche-compare exit=0" in log
    assert b"2314919 declarations accepted" in log
    removed = []
    for part in diff.decode().split("\n+++ ")[1:]:
        file = part.split("\t", 1)[0]
        assert file in {
            "AlgebraicGeometry/CurvesAndAbelianSchemes/Definitions/Algebra/SemialgebraHom.lean",
            "ArtinConjecture/SolubleLayers/AutomorphicForms/RankinSelberg/DefiniteUnitaryGroup.lean",
            "GaussianModel/RationalPoints/Theorems.lean",
            "GaussianModel/RationalPoints/Main.lean",
            "ArtinConjecture/SolubleLayers/AutomorphicForms/AutomorphicFamilies/WhittakerMeasureStatement.lean",
        }
        rows = part.split("\n--- ", 1)[0].splitlines()
        start, count = map(int, re.match(r"@@ -(\d+),(\d+) ", rows[1]).groups())
        block = rows[2:]
        assert len(block) == count and all(x.startswith((" ", "-")) for x in block)
        text = (root / file).read_text().splitlines()
        post = [x[1:] for x in block if x.startswith(" ")]
        assert (
            len(post) == count - 1 and post == text[start - 1 : start - 1 + len(post)]
        ), file
        for j, x in enumerate(block, start):
            if x.startswith("-"):
                assert x.startswith(
                    ("-add_decl_doc ", "-#guard_msgs in #print axioms ")
                )
                removed.append([file, j, x[1:]])
    assert len(removed) == 5
    return {
        "compare_log_sha256": sha(log),
        "justified": len(w),
        "nongenerated_not_listed_as_justified": named,
        "patch_sha256": sha(diff),
        "matched_after_deletion": removed,
    }


def parse(root):
    # Pin every scanned source byte to the actual commit.
    git = subprocess.check_output(
        ["git", "-C", str(root), "ls-tree", "-r", "-z", REVISION]
    )
    counts = {}
    edges = {}
    token = {"solution": Counter(), "challenge": Counter()}
    files = Counter()
    first = {}
    for record in git.split(b"\0")[:-1]:
        info, raw = record.split(b"\t", 1)
        path = raw.decode()
        if not path.endswith(".lean") and path not in FIXTURE:
            continue
        data = (root / path).read_bytes()
        digest = hashlib.sha1(
            b"blob " + str(len(data)).encode() + b"\0" + data, usedforsecurity=False
        )
        assert info.split()[-1].decode() == digest.hexdigest(), path
        if not path.endswith(".lean"):
            continue
        name = path[:-5].replace("/", ".")
        assert name not in counts
        counts[name] = data.count(b"\n")
        targets = []
        for row in IMPORT.findall(data):
            fields = row.split(b"--")[0].decode().split()
            spec = [x for x in fields if x != "all"]
            assert len(spec) == 1
            targets.extend(spec)
        edges[name] = targets
        branch = "challenge" if name == "Challenge" else "solution"
        if SCAN.search(data):
            found = Counter(m.group().decode() for m in SCAN.finditer(data))
            token[branch].update(found)
            if branch == "solution":
                files.update(found.keys())
                for key in found:
                    first.setdefault(key, path)
    return counts, edges, token, files, first


def trace(target, lines, graph):
    q = deque([target])
    distance = {target: 0}
    while q:
        key = q.popleft()
        for item in graph.get(key, ()):
            if item not in distance:
                q.append(item)
                distance[item] = distance[key] + 1
    local = set(distance) & graph.keys()
    other = set(distance) - local
    ext = Counter(x.split(".")[0] for x in other)
    assert set(ext) <= {"Mathlib", "Lean"}
    return local, {
        "modules": len(local),
        "lines": sum(lines[x] for x in local),
        "by_tree": Counter(x.split(".")[0] for x in local),
        "external_imports": ext,
        "max_import_distance": max(distance.values()),
    }


def census(root, record):
    details = inspect_targets(root)
    if record:
        details["record"] = external(root, record, details)
    lines, graph, token, files, first = parse(root)
    subsets = {}
    totals = {}
    for s in TARGETS:
        subsets[s], totals[s] = trace(s, lines, graph)
    all_files = subsets["Results.All"]
    assert graph.keys() - all_files == {"Challenge"}
    # The public archive before the recorded five-line edit had 18,164,373.
    # This checkout already matches the five post-edit contexts.
    assert len(all_files) == 129496 and totals["Results.All"]["lines"] == 18164368, (
        len(all_files),
        totals["Results.All"]["lines"],
    )
    assert token["challenge"]["sorry"] == 516
    details.update(
        {
            "revision": REVISION,
            "import_closure": totals,
            "token_counts": token,
            "solution_files_with_token": files,
            "first_path": first,
        }
    )
    by_tree = Counter()
    for x in all_files:
        by_tree[x.split(".")[0]] += lines[x]
    details["solution_lines_by_tree"] = by_tree
    details["closure_intersections"] = {
        a: {b: len(p & subsets[b]) for b in TARGETS} for a, p in subsets.items()
    }
    return details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gln", type=Path)
    parser.add_argument(
        "--record", type=Path, help="local copy of MIT record directory"
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    root = args.gln.resolve()
    data = census(root, args.record)
    if args.output:
        assert args.output.resolve() != RESULT.resolve()
        args.output.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    else:
        expected = json.loads(RESULT.read_bytes())
        if not args.record:
            del expected["record"]
        assert data == expected
    print(
        json.dumps(
            {
                k: data[k]
                for k in ("token_counts", "solution_files_with_token", "first_path")
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
