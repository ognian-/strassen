"""Repeatable coordinate probes and fixed mixed purchases at total price nine."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from .mixed import data, margin, search

EDGES = list(combinations(range(7), 2))


def pairings(rest):
    if not rest:
        yield []
    for j in rest[1:]:
        for other in pairings([k for k in rest[1:] if j != k]):
            yield [(rest[0], j), *other]


def fans():
    for v in range(7):
        a = sum(1 << j for j, p in enumerate(EDGES) if v in p)
        for t in pairings([i for i in range(7) if i != v]):
            yield a + sum(1 << EDGES.index(e) for e in t)


def obligations():
    i, j = np.triu_indices(480, 1)
    code = data() @ np.arange(1, 8)
    diff = (code[i] != code[j]) @ (1 << np.arange(21))
    unique = sorted(set(map(int, diff)), key=lambda t: (t.bit_count(), t))
    minimal = []
    for x in unique:
        if not any((m & x) == m for m in minimal):
            minimal.append(x)
    A = list(fans())
    assert len(set(A)) == 105
    assert sorted(minimal) == sorted(A + [(1 << 21) - 1 - x for x in A])
    return sorted(Counter(v.bit_count() for v in unique).items()), i, j, diff


def mixed_four(i, j, diff):
    # First query e1 times (e2+e3). The other three are ordinary pairs.
    p = data()[:, 0] + data()[:, 1]
    same = ((p[i] - p[j]) ** 2).sum(axis=1)
    counts = Counter()
    closest = {}
    for trial in combinations(range(21), 3):
        m = sum(1 << v for v in trial)
        where = int((same + 10 * ((diff & m) != 0)).argmin())
        d = int(same[where])
        assert diff[where] & m == 0
        if d:
            counts[d] += 1
            if d not in closest:
                a = np.eye(7, dtype=int)
                X = [a[0], a[1] + a[2]] + [a[t] for v in trial for t in EDGES[v]]
                closest[d] = [trial, margin([tuple(p) for p in np.array(X).T.tolist()])]
    return [[d, count, *closest[d]] for d, count in sorted(counts.items())]


def table():
    with TemporaryDirectory() as d:

        def solve(name, more=""):
            exe = Path(d) / name
            check_output(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    "-o",
                    str(exe),
                    str(Path(__file__).with_name("_" + name + ".cpp")),
                ]
            )
            text = " ".join(map(str, fans())) + "\n" + more
            return [
                list(map(int, k.split()))
                for k in check_output([exe], text=True, input=text).splitlines()
            ]

        raw = solve("fanocover")
        assert sum(u[2] for u in raw) == 1 << 21
        limit = [min(t for t, d, n, w in raw if d >= r) for r in range(10)]
        requests = [
            (r, s) for r in range(10) for s in range((7 * r + 2) // 3, limit[r])
        ]
        trials = solve("fanodebt", "".join(f"{r} {s}\n" for r, s in requests))
        assert [tuple(x[:2]) for x in trials] == requests
    best = [limit[:], limit[:]]
    for r, s, t, total, positive, both, *row in trials:
        assert 0 <= both <= positive <= total
        for q, z in ((1, positive), (0, both)):
            if z:
                w, row = row[:21], row[21:]
                assert len(w) == 21 and sum(w) == s and min(w) >= 0
                A = [sum(c for j, c in enumerate(w) if a >> j & 1) for a in fans()]
                assert min(A) >= r and max(A) <= s + 3 * q - r
                best[q][r] = min(best[q][r], s)
        assert not row
    return {"binary": raw, "distinct": limit, "tests": trials, "cost": best}


def run(times=None, inputs=None):
    sizes, i, j, diff = obligations()
    records = []
    for n in range(6, 10):
        v, w = search(n, 3)
        records.append(v)
    return {
        "masks": sizes,
        "three": records,
        "margins": [margin(p) for p in w],
        "four": mixed_four(i, j, diff),
        "prices": table(),
    }
