"""Which declarations carry several otherwise disjoint proof paths?

A vertex is a named constant and a directed edge is an explicit occurrence
in its value. This is purely a statistic of the given terms. No application
of the graph operation changes a Lean declaration.
"""

import argparse
import hashlib
import json
from collections import defaultdict, deque
from itertools import pairwise
from pathlib import Path

from .trace_export import ARCHIVE

TESTS = [
    "classical",
    "cost",
    "charged",
    "seed",
    "entropy",
    "pascal",
    "jets",
    "covers",
    "points",
    "section",
    "assembly",
    "realization",
    "induction",
    "satake",
    "periods",
    "full_projector",
    "every_place",
    "sato_tate",
    "iwahori",
    "arthur",
    "translation",
    "round",
    "small_test",
    "maass_coefficient",
    "maass_algebraic",
    "wd_primitive",
    "zeta",
    "theta",
    "graph",
    "flow",
    "separation",
    "pair_order",
    "weil",
    "prices",
    "crossing",
    "circuit",
    "sort",
    "surface",
    "packing",
    "tower_lift",
    "ihara",
    "holomorphic",
    "entropy_split",
    "wd_complete",
    "wd_orientation",
    "cofinite",
    "motive_law",
    "wd_factors",
    "hecke_action",
    "symmetric_power",
    "cup_law",
    "zeta_orders",
    "support",
    "shtukas",
]
PACK = (
    "seed",
    "cost",
    "charged",
    "translation",
    "classical",
    "pascal",
    "entropy",
    "covers",
    "assembly",
    "pair_order",
    "separation",
    "realization",
    "periods",
    "wd_complete",
    "wd_factors",
    "hecke_action",
    "symmetric_power",
    "jets",
    "crossing",
)
AVOID = {
    "seed": ["classical", "charged", "cost", "points", "translation"],
    "cost": ["classical", "charged", "seed", "points", "translation"],
    "charged": ["classical", "seed", "points"],
    "translation": ["classical", "seed", "charged"],
    "pascal": ["classical", "entropy", "assembly", "seed"],
    "classical": ["assembly", "entropy", "pascal", "covers", "points"],
    "entropy": ["classical", "assembly", "covers"],
    "pair_order": ["assembly", "separation", "classical"],
    "separation": ["pair_order", "assembly", "classical"],
    "wd_complete": ["classical", "assembly", "periods"],
    "jets": ["classical", "pascal", "seed"],
}


def requests(a):
    rows = a["public"] + [i for i in a["controls"] if i in a["roots"]]
    return "".join(f"R\t{a['roots'][x]['declaration']}\n" for x in rows) + "".join(
        f"P\t{a['clients'][x]['declaration']}\n" for x in TESTS
    )


def parsed_rows(path, a):
    """Read and validate a graph from reach --routes, preserving request order."""
    names, graph, primary, probes = {}, {}, [], []
    with path.open() as f:
        for row in f:
            k, x, *z = row.rstrip("\n").split("\t")
            i = int(x)
            if k == "D":
                assert i not in names
                names[i] = z[1]
            elif k == "V":
                assert i not in graph
                graph[i] = tuple(map(int, z))
                assert len(graph[i]) == len(set(graph[i]))
            elif k == "S":
                primary.append(i)
            elif k == "P":
                probes.append(i)
            elif k == "G":
                assert i == a["counts"]["declarations"]
            else:
                raise ValueError(k)
    for i in primary + probes:
        graph.setdefault(i, ())
    assert graph.keys() == names.keys() and all(
        v in names for row in graph.values() for v in row
    )
    return graph, names, primary, probes


def parse(path, a):
    """Retain the complete induced value graph from the named roots to the tests."""
    graph, names, primary, probes = parsed_rows(path, a)
    roots = a["public"] + [i for i in a["controls"] if i in a["roots"]]
    assert [a["roots"][k]["id"] for k in roots] == primary
    assert [a["clients"][k]["id"] for k in TESTS] == probes
    return (
        graph,
        names,
        dict(zip(roots, primary, strict=True)),
        dict(zip(TESTS, probes, strict=True)),
    )


def backwards(graph):
    rev = {i: [] for i in graph}
    for x, children in graph.items():
        for y in children:
            rev[y].append(x)
    return rev


def distances(rev, target, avoid=None):
    assert target != avoid
    d = {target: 0}
    q = [target]
    for v in q:
        for x in rev[v]:
            if x != avoid and x not in d:
                d[x] = 1 + d[v]
                q.append(x)
    return d


def packing(graph, sources, target, rev=None, d=None):
    """Maximal number of vertex-disjoint paths except for their common end.

    An in-node is 2*i, an out-node is 2*i+1. Split arcs have capacity one.
    Adjacencies of different declarations have effectively infinite capacity.
    Source declarations also have capacity one. Both extremal cuts are checked
    without referring to the flow.
    """
    assert target not in sources
    if rev is None:
        rev = backwards(graph)
    if d is None:
        d = distances(rev, target)
    S = [2 * i for i in sources if i in d]
    T = 2 * target
    flow = set()
    anti = defaultdict(set)

    def visit(roots, back=False):
        q = deque(roots)
        pred = dict.fromkeys(roots, 0)
        while q:
            v = q.popleft()
            if v == T and not back:
                break
            u = v // 2
            # A split edge is either unused (forward) or used (backwards).
            if ((u * 2, u * 2 + 1) in flow) == (bool(v % 2) != back) and (
                v ^ 1
            ) not in pred:
                pred[v ^ 1] = v
                q.append(v ^ 1)
            if bool(v % 2) != back:
                cand = (
                    2 * x + int(back)
                    for x in (rev[u] if back else graph[u])
                    if x != u and x in d
                )
            else:
                cand = sorted(anti.get(v, ()))
            for w in cand:
                if w not in pred:
                    pred[w] = v
                    q.append(w)
        return pred

    starts = []
    while True:
        mark = visit(S)
        if T not in mark:
            break
        v = T
        while u := mark[v]:
            if (v, u) in flow:
                flow.remove((v, u))
                if (u ^ 1) != v:
                    anti[u].remove(v)
                    anti[v].remove(u)
            else:
                assert (u, v) not in flow
                flow.add((u, v))
                if (u ^ 1) != v:
                    anti[u].add(v)
                    anti[v].add(u)
            v = u
        starts.append(v)
        assert v in S and len(starts) == len(set(starts))
    back = visit([T], True)
    early = sorted(x for x in d if 2 * x in mark and 2 * x + 1 not in mark)
    late = sorted(x for x in d if 2 * x not in back and 2 * x + 1 in back)
    step = {u: v for u, v in flow}
    assert len(step) == len(flow)
    paths = []
    for v in starts:
        walk = [v // 2]
        while v != T:
            assert step[v] == v + 1
            v = step[v + 1]
            walk.append(v // 2)
            assert len(walk) <= len(graph)
        paths.append(walk)
    check_packing(graph, sources, target, paths, early, late)
    return {"size": len(paths), "early": early, "late": late, "paths": paths}


def check_packing(graph, sources, target, paths, *cuts):
    """Disjoint paths give the lower bound. Either cut gives the upper bound."""
    used = set()
    for path in paths:
        assert path[0] in sources and path[-1] == target
        for u, v in pairwise(path):
            assert u not in used and u != target and v in graph[u]
            used.add(u)
    for cut in cuts:
        drop = set(cut)
        assert len(drop) == len(paths) == len(cut) and target not in drop
        seen = drop | set(sources)
        queue = [k for k in sources if k not in drop]
        for x in queue:
            assert x != target
            for y in graph[x]:
                if y not in seen:
                    queue.append(y)
                    seen.add(y)


def audit(path, a, p):
    adj, names, roots, tests = parse(path, a)
    rev = backwards(adj)
    src = [roots[n] for n in a["primary"]]
    checks = 0
    packed, avoid, labels = {}, {}, set(src)
    for n, t in tests.items():
        d = distances(rev, t)
        assert [x for x, v in roots.items() if v in d] == a["clients"][n]["value"]
        for x, v in roots.items():
            if v not in d or v == t:
                continue
            trace = p["routes"][x][n]["value"].split()
            assert d[v] == len(trace)
            for step in trace:
                assert step.startswith("v")
                q = int(step[1:])
                assert q in adj[v]
                v = q
            assert v == t
            checks += 1
        if n in PACK:
            rec = packing(adj, src, t, rev, d)
            packed[n] = rec
            labels.add(t)
            for row in rec["paths"]:
                labels.update(row)
        for omit in AVOID.get(n, ()):
            rest = distances(rev, t, tests[omit])
            assert rest.keys() <= d.keys()
            gone = [
                a["public"].index(x) + 1
                for x in a["primary"]
                if roots[x] in d and roots[x] not in rest
            ]
            avoid.setdefault(n, {})[omit] = gone
    return {
        "corridor_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "nodes": len(adj),
        "edges": sum(map(len, adj.values())),
        "distances": checks,
        "requests": TESTS,
        "names": {str(v): names[v] for v in labels},
        "removed_clients": avoid,
        "packing": packed,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--requests", type=Path)
    parser.add_argument("--graph", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions required")
    a = json.loads((args.archive / "gln_terms.json").read_bytes())
    if args.requests:
        args.requests.write_text(requests(a))
    if args.graph:
        p = json.loads((args.archive / "gln_paths.json").read_bytes())
        d = audit(args.graph, a, p)
        if args.out:
            assert args.out.resolve().parent != ARCHIVE.resolve()
            args.out.write_text(
                json.dumps(d, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
            )
        else:
            assert d == json.loads((ARCHIVE / "gln_routes.json").read_bytes())
        print(
            d["nodes"],
            d["edges"],
            d["distances"],
            {k: v["size"] for k, v in d["packing"].items()},
        )


if __name__ == "__main__":
    main()
