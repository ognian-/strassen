"""Independent small-export check, using sets per expression and plain graph walks.

Intended for local controls, never for the full hundred-gigabyte export.
Inputs can be piped through the two C++ readers without touching either repository.
"""

import argparse
import json
from collections import Counter, deque
from pathlib import Path


def escape(s):
    t = {
        "\\": r"\\",
        ".": r"\.",
        "#": r"\#",
        "\0": r"\0",
        "\n": r"\n",
        "\r": r"\r",
        "\t": r"\t",
    }
    return "".join(t.get(c, c) for c in s)


def read_small(lines):
    names = [""]
    refs = []
    for i, line in enumerate(lines):
        row = json.loads(line)
        if i == 0:
            assert row["meta"]["format"]["version"] == "3.1.0"
        elif "in" in row:
            assert len(names) == row.pop("in")
            ((k, d),) = row.items()
            parent = names[d["pre"]]
            s = escape(d["str"]) if k == "str" else "#" + str(d["i"])
            names.append((parent + "." if d["pre"] else "") + s)
        elif "il" in row:
            continue
        elif "ie" in row:
            assert row.pop("ie") == len(refs)
            ((k, d),) = row.items()
            if k == "const":
                S = frozenset([d["name"]])
            elif k == "proj":
                S = refs[d["struct"]] | frozenset([d["typeName"]])
            elif k in {"app", "lam", "forallE", "letE", "mdata"}:
                S = frozenset().union(
                    *(
                        refs[d[t]]
                        for t in ("fn", "arg", "type", "value", "body", "expr")
                        if t in d
                    )
                )
            else:
                assert k in {"sort", "strVal", "natVal", "bvar"}
                S = frozenset()
            refs.append(S)
        else:
            ((k, d),) = row.items()
            if k == "inductive":
                order = ("types", "ctors", "recs")
                assert set(d) == set(order)
                groups = [(tag, d[tag]) for tag in order]
            else:
                groups = [(k, [d])]
            for tag, group in groups:
                for q in group:
                    S = set()
                    if "value" in q:
                        S.update(refs[q["value"]])
                    for r in q.get("rules", []):
                        S.update(refs[r["rhs"]])
                    x = q["name"]
                    yield x, tag, names[x], sorted(refs[q["type"]]), sorted(S)


def parse_tsv(lines):
    def ids(s):
        return list(map(int, s.split(","))) if s else []

    for line in lines:
        n, tag, name, t, v = line.rstrip("\n").split("\t")
        yield int(n), tag, name, ids(t), ids(v)


def walk(G, x, mode):
    """Minimum distances for each legal path language, including cyclic inputs."""
    start = mode not in {"a", "t"}
    d = {x: 0} if start else {}
    Q = deque([(x, 0)])
    while Q:
        i, k = Q.popleft()
        for e, label in zip(G[i][2:], ("t", "v")):
            if mode in {"v", "u"} and label != ("v" if mode == "v" else "t"):
                continue
            if not k and not start and label != ("v" if mode == "a" else "t"):
                continue
            for y in e:
                if y not in d:
                    d[y] = k + 1
                    Q.append((y, k + 1))
    return d


def check_graph(L, requests, out):
    G = {x: r for x, *r in L}
    names = {r[1]: x for x, r in G.items()}
    roots = []
    P = set()
    assigned = []
    absent = set()
    for line in requests:
        tag, n = line.rstrip("\n").split("\t")
        if n not in names:
            absent.add(n)
        if tag in {"R", "C"}:
            assigned.append((len(roots), n))
            roots.append(n)
        elif tag == "P":
            P.add(n)
        else:
            assigned.append((62 if tag == "A" else 63, n))
    masks = {x: [0] * 5 for x in G}
    expected = set()
    for bit, n in assigned:
        if n not in names:
            continue
        x = names[n]
        for j, m in enumerate(("v", "u", "a", "t", "*")):
            d = walk(G, x, m)
            for i in d:
                masks[i][j] |= 1 << bit
                if x != i and bit < 62 and G[i][1] in P and m in {"v", "a", "t"}:
                    expected.add((bit, m, i, d[i]))
    hist = Counter((k, m) for row in masks.values() for k, m in enumerate(row))
    witness = set()
    saved = set()
    for line in out:
        k, *a = line.rstrip("\n").split("\t")
        if k == "F":
            j, m, count = map(int, a)
            assert hist.pop((j, m)) == count
        if k == "M":
            x, *ms = map(int, a)
            assert ms == masks[x]
            saved.remove(x)
        if k == "X":
            absent.remove(a[0])
        if k == "D":
            x, ty, n = a
            assert G[int(x)][:2] == [ty, n]
            saved.add(int(x))
        if k == "W":
            i, m, y, *path = a
            x = names[roots[int(i)]]
            for j, e in enumerate(path):
                tag, z = e[0], int(e[1:])
                assert tag in {"v", "t"} and z in G[x][2 + (tag == "v")]
                if m == "v" or not j:
                    assert tag == ("t" if m == "t" else "v")
                x = z
            assert x == int(y)
            witness.add((int(i), m, x, len(path)))
    assert not hist and not saved and not absent and witness == expected
    return len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ndjson", type=Path)
    parser.add_argument("tsv", type=Path)
    parser.add_argument("requests", type=Path)
    parser.add_argument("paths", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions required")
    with args.ndjson.open("rb") as f, args.tsv.open(encoding="utf-8") as g:
        A = list(read_small(f))
        B = list(parse_tsv(g))
    assert A == B
    with args.requests.open() as f, args.paths.open() as g:
        paths = check_graph(A, f, g)
    print(
        json.dumps(
            {"constants": len(A), "paths": paths, "expressions_and_walks_agree": True}
        )
    )


if __name__ == "__main__":
    main()
