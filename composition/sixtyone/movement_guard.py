"""When damaged tuples force three comparisons on the pilot's whole cell."""

import json
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from pathlib import Path

from ..fiftynine.spiralwalk import extend, play, program, repair
from ..fiftyseven.rightsets import read
from ..sixty.movement_pilots import prove
from ..sixty.movement_walk import LABELS

PREFIX = {(53, 52), (53, 65)}
EXTRA = (53, 63)


def closure(row):
    r = set(row)
    while True:
        extra = {(i, k) for i, j in r for h, k in r if j == h}
        if extra <= r:
            return frozenset(r)
        r |= extra


def joint(x, y):
    if any((b, a) in y for a, b in x):
        return None
    z = closure(x | y)
    return z if all(a != b for a, b in z) else None


def pilot():
    P0 = read("spiralwalk", 59)["groups"][1]["paths"]
    return next(row for row in P0 if row[1] == LABELS)


def explore(i, rules):
    V, ok, u = program(i)
    P, _ = play(i, LABELS)
    out = []

    def visit(m, S, A):
        if not m:
            out.append((S, tuple(A)))
            return
        viable = [x for x in V(m)[2] if ok(m ^ 1 << x, 8)]
        score = min(V(m ^ 1 << x)[:2] for x in viable)
        good = [x for x in viable if V(m ^ 1 << x)[:2] == score]
        if min(good) < 50:
            good = [min(good)]
        for q in good:
            if any((x, q) in S for x in good):
                continue
            B = S if len(good) == 1 else closure(S | {(q, x) for x in good if x != q})
            visit(m ^ 1 << q, B, [*A, q])

    visit(u ^ 1 << P[0], rules, [P[0]])
    return out


def checks(i, rules, old, k):
    target = repair(i, play(i, old)[0])[-2:]
    paths = []
    each = {}
    prices = Counter()
    # Test necessity on the first two tuples. Test sufficiency on all rows.
    for s, path in explore(i, rules):
        names = sorted(range(50, 67), key=lambda x: sum(b == x for _, b in s))
        action = [names.index(x) + 50 for x in range(50, 67)]
        actual, w = play(i, action)
        assert path == actual
        paths.append((0, 0, w, path))
        q = repair(i, path)
        delta = tuple(a - b for a, b in zip(q[-2:], target, strict=True))
        assert min(delta) >= 0
        prices[delta] += 1
        if max(delta):
            assert not joint(PREFIX | {EXTRA}, s)
        else:
            if k == 0:
                assert PREFIX <= s
            if k == 1 and (t := joint(PREFIX, s)):
                assert EXTRA in t
            each[s] = w + q[0]
    stats = prove({"key": i, "paths": paths})
    program.cache_clear()
    repair.cache_clear()
    return [stats, sorted(prices.items())], each


def splits():
    cell = pilot()
    rules = closure(map(tuple, cell[-2]))
    assert extend(rules)[0] == cell[0]
    G = closure(rules | PREFIX | {EXTRA})
    old = read("stopwork")["names"][14]
    states = {G: 0}
    records = []
    for k, i in enumerate(read("movement_walk", 60)["damage"]):
        item, pay = checks(i, rules, old, k)
        nxt = {}
        for p, t in states.items():
            for q, w in pay.items():
                u = joint(q, p)
                if u:
                    assert u not in nxt
                    nxt[u] = t + w
        states = nxt
        records.append([*item, len(states)])
    families = []
    for p, t in states.items():
        n, v = extend(p)
        assert n > 0 and play(1653, v)[0] == tuple(cell[-1])
        families.append((t, v, n))
    assert sum(n for _, _, n in families) == extend(G)[0]
    assert len(records) == 24 and len(states) == 72
    tested = 0
    ok = []
    for a, b in combinations(range(50, 67), 2):
        v = LABELS.copy()
        v[a - 50], v[b - 50] = v[b - 50], v[a - 50]

        def admit(edges, v=v):
            return all(v[i - 50] < v[j - 50] for i, j in edges)

        if admit(rules):
            tested += 1
            if admit(G):
                ok.append([a, b])
    previous = read("movement_switch", 60)
    assert tested == previous["tested"] and ok == previous["screen"]
    return {
        "pilot": cell[0],
        "orders": extend(G)[0],
        "edge": sorted(G - rules),
        "hist": sorted(Counter(t for t, _, _ in families).items()),
        "extremes": [min(families), max(families)],
        "tests": records,
        "screen": ok,
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(splits(), indent=2) + "\n")
