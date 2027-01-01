"""A lost physical address after the first response. Charge the retained answer once."""

import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from ..fiftyseven.movement import read
from ..sixty.movement_double import CORE, DOUBLE, SINGLE, A, B, exclude
from ..sixty.movement_stock import HARD, mask, t

TRAP = CORE | {
    1424,
    1268,
    1061,
    1429,
    1420,
    925,
    1423,
    894,
    756,
    778,
    1367,
    1451,
    1647,
    473,
    661,
    1209,
    460,
}
ONE = [
    (0, 3762),
    (3, 2826),
    (4, 2964),
    (5, 4386),
    (6, 4386),
    (7, 3762),
    (8, 105),
    (10, 2340),
    (13, 798),
    (17, 798),
    (19, 138),
    (220, 3762),
    (304, 2037),
    (356, 936),
    (436, 936),
    (546, 624),
    (634, 584),
    (938, 102),
    (1561, 303),
    (322, 468),
    (1980, 468),
    (195, 624),
    (574, 312),
    (639, 980),
    (772, 105),
    (1045, 1734),
    (1192, 102),
    (1229, 102),
    (2299, 1014),
    (1017, 584),
    (899, 102),
    (898, 102),
    (484, 312),
    (769, 201),
    (649, 677),
]
TWO = [
    (0, 475),
    (3, 404),
    (4, 546),
    (5, 522),
    (6, 522),
    (7, 190),
    (8, 98),
    (10, 428),
    (17, 71),
    (89, 95),
    (90, 190),
    (241, 475),
    (325, 261),
    (347, 71),
    (381, 71),
    (599, 95),
    (807, 105),
    (942, 35),
    (943, 28),
    (963, 285),
    (987, 28),
    (1249, 28),
    (1288, 28),
    (3893, 7),
    (3938, 7),
    (4541, 7),
    (4670, 7),
    (668, 7),
    (215, 47),
    (467, 71),
    (561, 24),
    (607, 24),
    (683, 9),
    (515, 24),
    (3219, 19),
    (213, 9),
]


def children(V, j, b):
    return [
        (a, s, e - int((s >> j & 1) != b)) for a, s, e in V if e or (s >> j & 1) == b
    ]


def root(V, stock, j):
    q = [j]
    for b in (0, 1):
        C = children(V, j, b)
        v = -1 if not C else t.bt.adaptive(C, sorted(stock - {j}), 4)[0]
        if v is None:
            return
        q.append(v)
    return q


def hard(V):
    old = read("movement_double_games", 60)
    assert V == [(a, int(s, 16), e) for a, s, e in old["rows"]]
    assert len(V) == 52
    blocks = []
    for j in sorted(B):
        q, n = t.bt.adaptive(children(V, j, 1), sorted(set(range(1669)) - {j}), 4)
        assert q is None
        blocks.append([j, n])
    return blocks


def reduced(arcs, strong):
    pins = mask(CORE | {1424})
    a = dict(arcs)
    assert mask(A) not in a and mask(B) not in a
    a[mask(A)] = 1
    a[mask(B)] = 2
    if strong:
        for m, d in arcs.items():
            if d >= 2 and m & mask(B):
                k = m & ~mask(B)
                a[k] = max(a.get(k, 0), d - 1)
    return sorted(
        {
            (m & ~pins, d - (m & pins).bit_count())
            for m, d in a.items()
            if d > (m & pins).bit_count()
        },
        key=lambda z: (z[0].bit_count(), -z[1], z[0]),
    )


def proof(arcs, strong):
    U = 546 if strong else 4698
    R = reduced(arcs, strong)
    W = TWO if strong else ONE
    rows = [(R[i][0], R[i][1], w) for i, w in W]
    assert rows[2][0] == mask(B)
    pattern = defaultdict(list)
    slack = 16 * U - sum(d * w for x, d, w in rows)
    for j in range(1669):
        p = tuple(i for i, (m, d, w) in enumerate(rows) if m >> j & 1)
        val = sum(rows[i][2] for i in p)
        assert val <= U
        if val >= U - slack:
            pattern[p].append(j)
    info = {
        "unit": U,
        "n": len(R),
        "slack": slack,
        "rows": [[j, w, d, hex(m)] for (j, w), (m, d, _) in zip(W, rows, strict=True)],
    }
    if not strong:
        assert rows[2][2] > slack
        return info
    count = Counter()
    weights = [x[2] for x in rows]

    def rec(stock, demand, k, h):
        count[k] += 1
        need = [i for i, d in enumerate(demand) if d]
        if not need:
            return True
        if not k:
            return False
        live = {}
        avail = [[] for i in demand]
        hits = [0] * len(demand)
        for p, copies in stock.items():
            r = h - U + sum(weights[j] for j in p if demand[j])
            if r < 0:
                continue
            live[p] = copies
            for i in p:
                if demand[i]:
                    avail[i].append((p, r))
                    hits[i] += copies
        if any(hits[i] < demand[i] for i in need):
            return False
        z = min(need, key=lambda i: (len(avail[i]), hits[i], -weights[i]))
        for p, r in avail[z]:
            n = live.pop(p)
            left = live.copy()
            if n > 1:
                left[p] = n - 1
            q = demand.copy()
            for i in p:
                q[i] = max(0, q[i] - 1)
            if rec(left, q, k - 1, r):
                return True
        return False

    assert not rec(
        {p: len(t) for p, t in pattern.items()}, [x[1] for x in rows], 16, slack
    )
    info.update(
        calls=sorted(count.items()),
        patterns=len(pattern),
        columns=sum(map(len, pattern.values())),
    )
    return info


def absent(arcs):
    prices = read("movement_double_prices", 60)
    bounds = []
    for key, drop in [("single", {1424}), ("double", {1423, 1424})]:
        x = prices[key]
        m = mask(CORE)
        forbidden = mask(drop | CORE)
        source = {
            (q & ~forbidden, d - (q & m).bit_count())
            for q, d in arcs.items()
            if d > (q & m).bit_count()
        }
        source |= {(mask(A), 1), (mask(B), 2)}
        assert all((int(q, 16), d) in source for _, w, d, q in x["rows"])
        q = [(int(u, 16), w, d) for _, w, d, u in x["rows"]]
        assert (
            max(sum(w for u, w, _ in q if u >> i & 1) for i in range(1669)) == x["unit"]
        )
        old = sum(w * d for _, w, d in q)
        add = next(w for u, w, d in q if u == mask(B) and d == 2)
        bounds.append([old, add, x["unit"]])
    # Only one selected ordinary row touches B. It has at least two hits,
    # so it cannot be tight and survives the loss of any one member.
    selected = prices["double"]["rows"]
    shared = [
        [i, w, d, sorted(k for k in B if int(m, 16) >> k & 1)]
        for i, w, d, m in selected
        if int(m, 16) & mask(B)
    ]
    assert len(shared) == 2 and shared[1][-1] == sorted(B - {1421})
    assert json.loads(json.dumps(exclude(selected))) == prices["exclusion"]
    return {"charges": bounds, "meet": shared}


def substitute(tree, e, z):
    if isinstance(tree, int):
        return tree
    a, b, c = tree
    return [z if a == e else a, substitute(b, e, z), substitute(c, e, z)]


def repair(K, original, V, z):
    trees = {}
    errors = []
    allkeys = K | {z}
    depth = Counter()
    for u, q in original:
        assert u not in trees
        crew = V[u]
        used, _ = t.bt.replay(crew, q)
        assert set(used) <= K
        for e in sorted(set(used) & B):
            try:
                t.bt.replay(crew, substitute(q, e, z))
            except AssertionError:
                errors.append([u, e])
        patches = []
        for e in sorted(B & allkeys):
            h = q if e == q[0] else substitute(q, e, z)
            try:
                t.bt.replay(crew, h)
            except AssertionError:
                patches.append(e)
        changes = {}
        if patches:
            for j in sorted(allkeys):
                trials = [root(crew, allkeys - {e}, j) for e in sorted(B & allkeys)]
                if all(trials):
                    changes = dict(zip(sorted(B & allkeys), trials, strict=True))
                    break
            assert changes
        trees[u] = changes
        for e in sorted(B & allkeys):
            h = changes[e] if changes else q if e == q[0] else substitute(q, e, z)
            keys, hist = t.bt.replay(crew, h)
            assert set(keys) <= allkeys and (e == h[0] or e not in keys)
            assert hist[-1][0] <= 5
            depth[hist[-1][0]] += 1
    assert set(trees) == set(V)
    return {
        "stock": sorted(allkeys),
        "new": z,
        "errors": errors,
        "depths": sorted(depth.items()),
        "replace": [
            [u, sorted(changes.items())] for u, changes in trees.items() if changes
        ],
    }


def work(arcs, V):
    assert len(arcs) == 26395 and len(V) == 650 and arcs[mask(CORE)] == 2
    policies = read("movement_double_policies", 60)
    menu = read("movement_stock", 60)
    x = set(menu["stock"]["1423"]["stock"])
    answer = []
    for K, q, z in [
        (x, menu["trees"], 1418),
        (SINGLE, policies["results"][1]["trees"], 1418),
        (DOUBLE, policies["results"][2]["trees"], 1418),
    ]:
        answer.append(repair(K, q, V, z))
    assert not answer[1]["errors"] and not answer[2]["errors"]
    failed = answer[0]["replace"][0][0]
    roots = [
        j
        for j in sorted(x | {1418})
        if all(root(V[failed], (x | {1418}) - {e}, j) for e in [1418, 1419])
    ]
    assert roots == [1419]
    for alt in (x | {1418}, SINGLE | {1418}, DOUBLE | {1418}):
        t.bt.verify(alt, arcs)
    t.bt.verify(TRAP, arcs)
    blocks = [
        hex(q)
        for q, d in sorted(arcs.items())
        if (q & mask(TRAP)).bit_count() == d and (q & mask(B & TRAP)).bit_count() == 2
    ]
    bad = V[7717535748]
    witness = next(
        [i, j]
        for i, (a, x, r) in enumerate(bad)
        for j, (b, y, s) in enumerate(bad)
        if a != b
        and hex(x ^ y) in blocks
        and ((x ^ y) & mask(TRAP)).bit_count() == 1 + r + s
    )
    assert all(root(V[HARD], TRAP - {e}, 1341) for e in TRAP & B)
    controls = [
        len(set(k["stock"]) & B)
        for j, k in sorted(menu["stock"].items())
        if j != "failed"
    ]
    controls.extend(len(set(k["keys"]) & B) for k in policies["results"][1:])
    assert controls == [1] * 6 + [2, 2]
    return {
        "hard": hard(V[HARD]),
        "absent": absent(arcs),
        "first": proof(arcs, False),
        "second": proof(arcs, True),
        "trap": [7717535748, witness, blocks],
        "old_hits": controls,
        "policies": answer,
        "forced": [failed, roots],
    }


def run():
    _, raw, arcs, ids = t.tables()
    return work(arcs, {i: t.bt.options(i, raw) for i in ids})


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), separators=(",", ":"), sort_keys=True) + "\n"
    )
