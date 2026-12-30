"""Follow the public terms through definitions, stopping before theorem bodies.

The solution support can be read from the complete both.tsv selection plus
the type rows of public theorems from delta2.tsv (same numeric name IDs).
Inductive packages and quotient primitives are included as a second check.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .conversion import Trees
from .type_alignment import read_match


def graph(path, extra=None):
    rows = {}
    names = {}
    packages = {}
    quotient = []
    stack = []

    def visit(line, only=False):
        nonlocal stack
        n, k, label, ty, body = line.rstrip("\n").split("\t")
        i = int(n)
        row = (k, label, ty, "" if k == "thm" else body)
        if i in rows:
            assert only and row == rows[i] and names[label] == i
            return
        assert label not in names and (not only or k == "thm")
        rows[i] = row
        names[label] = i
        if k == "quot":
            quotient.append(i)
            packages[i] = quotient
        if k == "types":
            if stack and rows[stack[-1]][0] == "recs":
                stack = []
        elif k in {"ctors", "recs"}:
            assert stack and (k == "recs" or rows[stack[-1]][0] != "recs")
        else:
            assert not stack or rows[stack[-1]][0] == "recs"
            stack = []
            return
        stack.append(i)
        packages[i] = stack

    with path.open() as f:
        for line in f:
            visit(line)
    if extra:
        diag, public = extra
        with diag.open() as f:
            for line in f:
                if line.split("\t", 3)[2] in public:
                    visit(line, True)
    return rows, names, packages


def closure(g, roots, with_packages):
    rows, names, packages = g
    todo = [names[n] for n in roots]
    support = {}
    while todo:
        i = todo.pop()
        k, label, t, v = rows[i]
        if label in support:
            continue
        targets = []
        for vals in (t, v):
            ids = list(map(int, vals.split(","))) if vals else []
            targets.append(tuple(sorted(rows[x][1] for x in ids)))
            todo.extend(ids)
        if with_packages and i in packages:
            todo.extend(packages[i])
            targets.append(tuple(rows[x][1] for x in packages[i]))
        support[label] = (k, *targets)
    return support


def digest(support):
    h = hashlib.sha256()
    for name in sorted(support):
        h.update(json.dumps([name, support[name]], ensure_ascii=False).encode() + b"\n")
    return h.hexdigest()


def binder_equivalence(trees):
    # Work bottom up, including children underneath every changed binder.
    ids = {}
    keys = []
    for term in trees.nodes:
        tag = term[0]
        if tag in {"lam", "forallE"}:
            key = (tag, keys[term[2]], keys[term[3]])
        elif tag == "app":
            key = (tag, keys[term[1]], keys[term[2]])
        elif tag == "letE":
            key = (tag, term[1], *(keys[e] for e in term[2:]))
        elif tag == "proj":
            key = (*term[:3], keys[term[3]])
        else:
            key = term
        keys.append(ids.setdefault(key, len(ids)))
    return keys


def run(folder, table):
    source = json.loads(table.read_text())
    public = set(source["public"])
    assert len(public) == 29
    left = graph(folder / "expected.tsv")
    right = graph(folder / "both.tsv", (folder / "delta2.tsv", public))
    tree = Trees()
    a = tree.read(folder / "delta.ndjson")
    b = tree.read(folder / "delta2.ndjson")
    flags = binder_equivalence(tree)
    with (folder / "compare.tsv").open() as f:
        matches = read_match(f)
    assert a.keys() == b.keys()

    def kind(name):
        p, t, v = a[name]
        P, T, V = b[name]
        result = []
        if p != P:
            result.append("universes")
        for what, r, s in (("type", t, T), ("value", v, V)):
            if what == "value" and matches[name].value_hole == "1":
                continue
            if r == s:
                continue
            result.append(what + ("-flags" if flags[r] == flags[s] else "-other"))
        return result

    details = {n: kind(n) for n in sorted(a) if kind(n)}
    assert details.keys() == source["deltas"].keys()
    report = {
        "public": source["public"],
        "all_deltas": dict(Counter(k for v in details.values() for k in v)),
        "beyond_flags": {
            name: labels
            for name, labels in details.items()
            if any(not label.endswith("-flags") for label in labels)
        },
    }
    for grouped in (False, True):
        support = closure(left, public, grouped)
        candidate = closure(right, public, grouped)
        assert support.keys() == candidate.keys(), (
            len(support),
            len(candidate),
            sorted(set(support) ^ set(candidate))[:5],
        )
        diff = [n for n in support if support[n] != candidate[n]]
        if diff:
            print("different edges", len(diff), diff[:10])
        assert not diff
        flags_changed = {}
        ignored = []
        admitted = []
        for n in sorted(support):
            m = matches[n]
            k = support[n][0]
            assert m.ref == m.other == k and m.params == "1"
            if m.value_hole == "1":
                assert k == "thm"
                admitted.append(n)
            elif k == "thm" and m.val == "0":
                ignored.append(n)
            for x in m.checks():
                if x == "body" and k == "thm":
                    continue
                field = {"body": "value", "type": "type"}[x]
                assert field + "-flags" in details[n], (field, n)
                flags_changed.setdefault(n, []).append(field)
        report["packages" if grouped else "direct"] = {
            "names": len(support),
            "kinds": dict(Counter(x[0] for x in support.values())),
            "type_edges": sum(len(x[1]) for x in support.values()),
            "body_edges": sum(len(x[2]) for x in support.values()),
            "graph_sha256": digest(support),
            "direct_admissions": len(admitted),
            "flags_changed": flags_changed,
            "other_differing_proof_bodies_ignored": len(ignored),
            "counts": dict(Counter(k for v in flags_changed.values() for k in v)),
        }
    assert (
        report["direct"]["names"] == 25674
        and report["direct"]["direct_admissions"] == 145
        and report["packages"]["names"] == 34255
        and report["packages"]["direct_admissions"] == 170
        and report["packages"]["counts"] == {"type": 63, "value": 4}
    )
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("delta", type=Path)
    p.add_argument("output", type=Path)
    if not __debug__:
        p.error("assertions required")
    args = p.parse_args()
    result = run(args.folder, args.delta)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    for mode in ("direct", "packages"):
        print(
            mode,
            {
                k: v
                for k, v in result[mode].items()
                if k not in ("flags_changed", "kinds")
            },
        )
