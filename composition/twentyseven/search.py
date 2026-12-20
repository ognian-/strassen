"""What the dual of an edge cover misses on a three-leg basis."""

import json
from itertools import combinations
from tempfile import TemporaryDirectory
from subprocess import check_output
from ..nine.matrix import build
from .common import HERE
from collections import Counter
from ..twentysix.retained import graphs
from ..twentysix.search import repairs
from .common import get, ARCHIVE


def paths(vs, edges):
    adj = [set() for _ in vs]
    for x, y in edges:
        i, j = vs.index(x), vs.index(y)
        adj[i].add(j)
        adj[j].add(i)

    def mask(*v):
        return sum(1 << j for j in v)

    small = set()
    large = set()
    for i, j in combinations(range(len(vs)), 2):
        if vs[i][0] != vs[j][0]:
            continue
        if j in adj[i]:
            small.add(mask(i, j))
            continue
        for x in adj[i] & adj[j]:
            small.add(mask(i, j, x))
        for x in adj[i] - adj[j]:
            for y in adj[x] & adj[j] - adj[i]:
                if len({vs[i][0], vs[x][0], vs[y][0]}) == 3:
                    large.add(mask(i, x, y, j))
    return sorted(small) + sorted(large)


def run(times, inputs):
    panel = get("retained")
    hist = Counter()
    records = []
    data = [(k, m, vs, edges, paths(vs, edges)) for k, m, vs, edges in graphs(ARCHIVE)]
    text = "".join(
        " ".join(map(str, [len(vs), len(bad), *bad])) + "\n"
        for k, m, vs, edges, bad in data
    )
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "packing_paths", HERE)], input=text, text=True
        ).splitlines()
    for (k, m, vs, edges, bad), r, line in zip(
        data, panel["records"], raw, strict=True
    ):
        ks = Counter(v.bit_count() for v in bad)
        assert not any(v & r[5] == v for v in bad)
        tests, *w = map(int, line.split())
        assert all(t in bad for t in w)
        assert (
            len(w) + r[3] <= len(vs)
            and sum(x.bit_count() for x in w) == sum(w).bit_count()
        )
        hist[len(vs), r[3], len(w)] += 1
        records.append(
            [k, m, len(vs) - r[3], len(edges), ks[2], ks[3], ks[4], w, tests]
        )
    prior = get("search")
    assert json.loads(json.dumps(repairs())) == prior["repairs"]
    q = prior["repairs"]["obstructions"]
    return dict(
        records=records,
        hist=sorted(hist.items()),
        restoration=Counter(len(t[0]) for t in q),
        priced={k: v["priced"]["bill"] for k, v in get("probes")["sectors"].items()},
    )
