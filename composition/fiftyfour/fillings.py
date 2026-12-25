"""Two releases with an edge test after every transposition."""

from collections import Counter, deque
from itertools import combinations, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from .common import old


def profile(d, e, X, Y):
    n = len(X)
    # Choose distinct positive representatives.
    A = [x + 3**d * (1 + j) for j, x in enumerate(X)]
    B = [x + 3**d * (1 + n + j) for j, x in enumerate(Y)]
    assert len(set(A + B)) == 2 * n
    L = [
        [next((z for z in range(d) if (a - b) % 3 ** (z + 1)), d) for b in B] for a in A
    ]

    def layers(p):
        return tuple(sorted(L[i][v] for i, v in enumerate(p)))

    early = tuple(sorted(list(range(d)) * (e // d)))
    admissible = {p: h for p in permutations(range(n)) if d not in (h := layers(p))}
    ok = tuple(sorted(list(range(d)) * (n // d)))
    targets = {p for p, h in admissible.items() if h == ok}
    src = [
        q + t
        for q in permutations(range(e))
        if layers(q) == early
        for t in permutations(range(e, n))
    ]
    valid = sum(p in admissible for p in src)
    assert src and targets
    floor = {
        p for p, h in admissible.items() if all(h.count(j) >= e // d for j in range(d))
    }

    # Independent reverse BFS. Score a blocked first image by its best next neighbor.
    def bfs(allowed):
        prev = dict.fromkeys(sorted(targets))
        todo = deque(prev)
        dist = dict.fromkeys(prev, 0)
        while todo:
            p = todo.popleft()
            for i, j in combinations(range(n), 2):
                q = list(p)
                q[i], q[j] = q[j], q[i]
                q = tuple(q)
                if q not in dist:
                    dist[q] = dist[p] + 1
                    prev[q] = p
                    if q in allowed:
                        todo.append(q)

        def best(blocked):
            q = [p for p in src if blocked or p in admissible]
            if not q:
                return [-2, []]
            candidates = [(dist[p], p) for p in q if p in dist]
            if not candidates:
                return [-1, []]
            length, p = min(candidates)
            walk = [p]
            while prev[p] is not None:
                p = prev[p]
                walk.append(p)
                assert p in allowed
            assert len(walk) == length + 1
            return [length, walk]

        return [best(False), best(True)]

    paths = bfs(admissible) + bfs(floor)
    return {
        "d": d,
        "e": e,
        "lists": [A, B],
        "start": len(src),
        "valid": valid,
        "target": len(targets),
        "prices": [z[0] for z in paths],
        "paths": [z[1] for z in paths],
    }


def audit(exe, n, e, d):
    text = check_output([exe, str(n), str(e), str(d)], text=True)
    records = []
    bins = []
    for line in text.splitlines():
        t, *data = line.split()
        row = list(map(int, data))
        if t == "count":
            total, early = row
        elif t == "record":
            z = profile(d, e, row[4 : 4 + n], row[4 + n :])
            assert z["prices"] == row[:4]
            records.append(z)
        else:
            assert t == "bin"
            bins.append(row)
    assert sorted(a["prices"] for a in records) == [x[:4] for x in bins]
    raw = Counter()
    for a, b, _, _, count in bins:
        raw[a, b] += count
    return {
        "size": [n, e, d],
        "trees": total,
        "early": early,
        "unfloored": sorted(raw.items()),
        "all": bins,
        "witnesses": records,
    }


def run(times, inputs):
    result = []
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "fill"
        check_output(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        for group in ((4, 2, 2), (6, 2, 2), (6, 4, 2), (6, 3, 3)):
            start = perf_counter()
            result.append(audit(exe, *group))
            times[str(group)] = perf_counter() - start
    separate = profile(
        4, 4, [24, 2, 42, 22, 60, 37, 24, 43], [15, 65, 49, 64, 66, 72, 72, 51]
    )
    assert separate["prices"][:2] == [4, 4]
    ctl = [
        profile(x["layers"], x["early"], x["A"], x["B"])
        for x in old("reroute")["examples"]
    ]
    return {"trees": result, "all_cross": separate, "controls": ctl}
