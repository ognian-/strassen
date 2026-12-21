"""One trusted physical step. Retain every subsequent legal word and its output."""

from collections import Counter, defaultdict
from functools import cache

from .common import get


def choices(rows):
    # Assign every domain to a common first letter. The address for a
    # letter class only has to separate its possible residuals.
    d = defaultdict(list)
    for i, r in enumerate(rows):
        for a, t in r:
            d[a].append((i, t))
    upper = max(map(len, d.values()))
    out = []
    from itertools import combinations

    for cap in range(1, upper + 1):
        links = [[] for r in rows]
        for a, v in sorted(d.items()):
            for k in range(1, len(v) + 1):
                for block in combinations(v, k):
                    if len({t for i, t in block}) > cap:
                        continue
                    m = sum(1 << i for i, t in block)
                    for i, t in block:
                        links[i].append((a, m))

        @cache
        def cover(m):
            if not m:
                return ()
            b = (m & -m).bit_length() - 1
            return min(
                (((a, w), *cover(m ^ w)) for a, w in links[b] if w & m == w), key=len
            )

        p = cover((1 << len(rows)) - 1)
        out.append([cap, len(p), p])
    return out


def color(rows, k):
    used = set()
    sol = [-1] * len(rows)

    def visit(i):
        if i == len(rows):
            return True
        for c in range(k):
            s = {(a, c) for a, t in rows[i]}
            if not s & used:
                sol[i] = c
                used.update(s)
                if visit(i + 1):
                    return True
                used.difference_update(s)
        return False

    return sol if visit(0) else None


def run(times, inputs):
    panel = get("targets")
    out = {}
    for mode, cases in panel["universal"].items():
        v = cases["depth1"]
        q = v["minimal"]
        direct = cases["depth0"]
        assert not direct["arcs"][1]
        rows = [
            [(tuple(a), q[t]) for a, t in arcs]
            for arcs in v["arcs"][1 : v["address"][0] + 1]
        ]
        adj = defaultdict(list)
        for i, r in enumerate(rows):
            assert len(r) == 2
            for a, t in r:
                adj[a].append((i, t))
        assert all(len(set(t for i, t in r)) == len(r) for r in adj.values())
        k = max(map(len, adj.values()))
        coloring = next(z for r in range(k, 2 * k + 1) if (z := color(rows, r)))
        # Count residuals reachable from the trusted first step, including sink.
        states = [0] + [t for r in v["arcs"][1 : v["address"][0] + 1] for a, t in r]
        reached = set(states)
        for x in states:
            for a, t in v["arcs"][x]:
                if t not in reached:
                    reached.add(t)
                    states.append(t)
        out[mode] = dict(
            degrees=Counter(map(len, adj.values())),
            pre=choices(rows),
            late=k,
            static=coloring,
            rows=rows,
            residuals=sorted({q[t] for t in reached}),
            control=v["rounds"],
        )
    return out
