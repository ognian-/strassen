"""Two trace panels, shared motion and the price of hiding it."""

from collections import Counter
from itertools import combinations, product

from ..fiftyfive import peripheral as p
from ..lvi_pilot import transport as t
from ._framegroup import Group
from .orderwords import PAIR


def product_orbit(s):
    """Reuse each coordinate transition on all simultaneous substitutions."""
    r = [s.frame(i) for i in range(len(s.G))]
    codes = {f: i for i, f in enumerate(r)}
    D = [[] for _ in s.gen]
    for f in r:
        for j, g in enumerate(s.gen):
            u = s.action(f, g)
            if u not in codes:
                codes[u] = len(r)
                r.append(u)
            D[j].append(codes[u])
    root = tuple(range(len(s.G)))
    found = {root}
    pending = [root]
    for node in pending:
        for d in D:
            x = tuple(d[j] for j in node)
            if x not in found:
                found.add(x)
                pending.append(x)
    return r, pending


def labels(q):
    states = sorted({x for t in q for x in t})
    index = {x: i for i, x in enumerate(states)}
    return states, sorted((index[a], index[b], q[a, b]) for a, b in q)


def cuts(st, edges, which):
    # The message specifies a single measurement and a decoding function.
    # Enumerate its subset of readings meaning "left".
    proposals = {}
    for j in which:
        values = sorted({v[j] for v in st})
        for i in range(1, len(values)):
            for part in combinations(values, i):
                mask = sum(
                    1 << k
                    for k, (a, b, _) in enumerate(edges)
                    if st[a][j] in part and st[b][j] not in part
                )
                if mask:
                    proposals.setdefault(mask, [j, part])
    goal = (1 << len(edges)) - 1
    for i in range(1, 5):
        for P in combinations(proposals, i):
            covered = 0
            for z in P:
                covered |= z
            if covered == goal:
                return [proposals[k] for k in P]
    raise ValueError("two visible binary measurements suffice with four messages")


def odd_cycle(n, edges):
    adj = [set() for _ in range(n)]
    for a, b, _ in edges:
        adj[a].add(b)
        adj[b].add(a)
    for a in range(n):
        U = [(a, 0)]
        paths = {(a, 0): [a]}
        for v, r in U:
            for j in sorted(adj[v]):
                key = j, 1 - r
                if key not in paths:
                    paths[key] = paths[v, r] + [j]
                    U.append(key)
        if (a, 1) in paths:
            return paths[a, 1]
    return []


def calibration(s, r, orbit, panel):
    result = []
    q = [(s.read(f, PAIR[0]), s.read(f, PAIR[1])) for f in r]
    for n in [1, 2, 4]:
        obs = Counter(
            (tuple(q[j][0] for j in state), tuple(q[j][1] for j in state))
            for state in orbit
        )
        for kind, table in [
            ("trace", s.tr),
            ("class", s.cls),
            ("based", list(range(len(s.G)))),
        ]:
            hist = Counter()
            for (a, b), c in obs.items():
                hist[tuple(table[v] for v in a), tuple(table[v] for v in b)] += c
            st, edges = labels(hist)
            item = {
                "power": n,
                "law": kind,
                "states": len(st),
                "edges": edges,
                "odd": odd_cycle(len(st), edges),
            }
            if n <= 2:
                sig = [tuple(row[k] for k in panel) for row in st]
                assert item["odd"] and all(sig[a] != sig[b] for a, b, _ in edges)
                assert (
                    len({tuple(s.tr[row[k]] for k in panel) for row in st}) == 3
                    if kind == "based"
                    else True
                )
                if kind == "trace":
                    item["selected"] = cuts(st, edges, panel)
                    item["adaptive"] = cuts(st, edges, range(len(s.G)))
                    arrows = Counter()
                    for a, b, w in edges:
                        arrows[sig[a], sig[b]] += w
                    assert len(arrows) == 6 and len(set(arrows.values())) == 1
                    item["arrows"] = [[*k, v] for k, v in sorted(arrows.items())]
                    item["panel"] = sig
            result.append(item)
        q = [(s.times[a][a], s.times[b][b]) for a, b in q]
    return result


def compare(s, r, orbit):
    ids = range(len(s.G))
    level = [s.differences(f, *PAIR) for f in r]
    floors = []
    ceilings = []
    for j in ids:
        values = {level[v[j]] for v in orbit}
        floors.append(tuple(map(min, zip(*values, strict=True))))
        ceilings.append(tuple(map(max, zip(*values, strict=True))))
    capable = [j for j in ids if ceilings[j][0] >= 2]
    two = Counter()
    for i, j in combinations(capable, 2):
        pairs = {(level[v[i]], level[v[j]]) for v in orbit}
        joint = [tuple(map(max, zip(*k, strict=True))) for k in pairs]
        two[tuple(map(min, zip(*joint, strict=True)))] += 1
    assert all(f[0] < 2 for f in floors)
    return {
        "lower": [[*a, k] for a, k in sorted(Counter(floors).items())],
        "upper": [[*a, k] for a, k in sorted(Counter(ceilings).items())],
        "pairs": [[*a, k] for a, k in sorted(two.items())],
        "candidates": capable,
    }


def run(times, inputs):
    s = Group()
    assert all(t.automorphism(g) for g in (t.A, t.B, t.C))
    steps = [s.words.index(a) for a in ("BC", "CB")]
    # Verify the reversed pullback convention on actual supported words.
    for j, g in product(steps, s.gen):
        f = s.frame(j)
        motion = tuple(v + 1 if v > 0 else v - 1 for v in g)
        assert s.action(f, g) == tuple(
            s.read(f, p.motion((v,), motion)) for v in range(1, 5)
        )
    pair = s.audit(*PAIR, steps)
    assert pair["worst"] == [3, 3, 0]
    for f, h in s.orbit([s.frame(steps[0])]).items():
        if s.differences(f[0], *PAIR)[0] == 1:
            fail = h
            break
    r, orbit = product_orbit(s)
    return {
        "starts": len(s.G),
        "assignments": len(r),
        "simultaneous": len(orbit),
        "settings": steps,
        "pair": pair,
        "first_fails": fail,
        "audit": compare(s, r, orbit),
        "calibration": calibration(s, r, orbit, steps),
    }
