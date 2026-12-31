"""The fixed addresses and an unavoidable disjunction at the minimum stock."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_output

from .movement_stock import HARD, dump, encode, mask, t

A = {281, 462, 629, 1046, 1171, 1184, 1198, 1212, 1226, 1240, 1254, 1268}
B = {1418, 1419, 1420, 1421, 1426, 1427, 1428, 1429}
CORE = {1341, 1425}
PILOT = {
    460,
    487,
    647,
    756,
    778,
    894,
    925,
    1061,
    1209,
    1243,
    1268,
    1367,
    1423,
    1428,
    1429,
    1451,
    1647,
} | CORE
SINGLE = (PILOT - {925, 1209}) | {938, 1265}
DOUBLE = (SINGLE - {1423}) | {294, 1065}
# Index among residual demands ordered by size, decreasing demand, then mask.
PRICES = [
    [
        (0, 282),
        (3, 204),
        (4, 360),
        (5, 234),
        (14, 360),
        (36, 282),
        (46, 33),
        (55, 234),
        (64, 48),
        (366, 282),
        (485, 141),
        (573, 78),
        (695, 78),
        (827, 78),
        (515, 78),
        (1375, 126),
        (1995, 15),
        (334, 78),
        (847, 78),
        (933, 7),
        (1066, 3),
        (1214, 12),
        (1538, 12),
        (917, 58),
        (1258, 12),
        (332, 22),
        (1344, 58),
        (1213, 12),
        (1583, 12),
        (1068, 33),
    ],
    [
        (0, 9),
        (2, 9),
        (4, 12),
        (5, 9),
        (14, 12),
        (36, 9),
        (55, 9),
        (366, 9),
        (485, 6),
        (568, 3),
        (679, 3),
        (830, 3),
        (847, 3),
        (521, 3),
        (1377, 3),
        (922, 2),
        (334, 3),
        (1345, 2),
        (938, 2),
        (333, 2),
    ],
]
EXTRA = [46, 1069, 1217, 1262, 1541]
FRACTIONS = [
    {
        232: 4,
        289: 4,
        460: 4,
        487: 12,
        494: 6,
        534: 2,
        576: 16,
        644: 4,
        665: 4,
        756: 33,
        778: 5,
        798: 31,
        806: 1,
        880: 3,
        894: 36,
        924: 30,
        1046: 36,
        1056: 14,
        1061: 30,
        1075: 6,
        1127: 34,
        1181: 12,
        1196: 4,
        1209: 16,
        1223: 2,
        1242: 36,
        1251: 12,
        1267: 1,
        1284: 6,
        1353: 28,
        1419: 36,
        1420: 36,
        1423: 36,
        1451: 28,
        1584: 4,
        1609: 12,
        1667: 8,
    },
    {
        287: 4,
        335: 4,
        420: 7,
        461: 5,
        487: 8,
        495: 2,
        534: 2,
        576: 12,
        756: 21,
        778: 1,
        795: 5,
        798: 23,
        894: 20,
        924: 18,
        1056: 24,
        1057: 1,
        1061: 19,
        1075: 5,
        1132: 24,
        1171: 24,
        1192: 4,
        1196: 4,
        1209: 4,
        1223: 6,
        1243: 24,
        1251: 12,
        1284: 5,
        1340: 1,
        1395: 9,
        1409: 24,
        1419: 24,
        1429: 24,
        1469: 4,
        1539: 4,
        1633: 14,
        1667: 8,
    },
]


def policy(path, V):
    """Prune unused entries from the heap and label occupied terminals."""

    def tree(i, R):
        labels = {a for a, _, _ in R}
        if len(labels) <= 1:
            return next(iter(labels), -1)
        assert i < 32 and path[i] >= 0
        j = path[i]
        return [
            j,
            *[
                tree(
                    2 * i + v,
                    [
                        (a, s, e - int((s >> j & 1) != v))
                        for a, s, e in R
                        if e or (s >> j & 1) == v
                    ],
                )
                for v in [0, 1]
            ],
        ]

    return tree(1, V)


def games(V, exe):
    assert len(V) == 52
    labels = sorted({a for a, _, _ in V})
    assert len(labels) == 3
    code = mask(i for i, (_, _, e) in enumerate(V) if e)
    full = (1 << len(V)) - 1
    truth = [
        mask(i for i, (_, w, _) in enumerate(V) if w >> j & 1) for j in range(1669)
    ]
    jobs = [set(q) for k in (1, 2) for q in combinations(sorted(B), k)]
    plan = []
    for q in jobs:
        # Offer even the constants, complements and all physical repeats.
        rows = [
            (j, x) for j, x in enumerate(truth) if j != 1424 and (j in q or j not in B)
        ]
        plan.append(
            f"{len(rows)} {full} {code} "
            + " ".join(
                str(mask(i for i, (a, _, _) in enumerate(V) if a == l)) for l in labels
            )
            + "\n"
        )
        plan.extend(f"{j} {x}\n" for j, x in rows)
    results = check_output([exe], text=True, input="".join(plan)).splitlines()
    out = []
    for q, line in zip(jobs, results, strict=True):
        ok, n, *path = map(int, line.split())
        assert ok == (len(q) == 2)
        tree = None
        if ok:
            tree = policy(path, V)
            keys, h = t.bt.replay(V, tree)
            assert set(keys) & B == q and 1424 not in keys and h[-1][0] <= 5
        out.append([sorted(q), n, tree])
    return {"rows": [[a, hex(s), e] for a, s, e in V], "games": out}


def price(arcs, double):
    absent = {1424, 1423} if double else {1424}
    m, n = mask(CORE), mask(CORE | absent)
    residual = defaultdict(int)
    for x, d in [*arcs.items(), (mask(A), 1), (mask(B), 2)]:
        v = d - (x & m).bit_count()
        if v > 0:
            residual[x & ~n] = max(residual[x & ~n], v)
    order = sorted(residual, key=lambda u: (u.bit_count(), -residual[u], u))
    rows = [(i, w, residual[order[i]], order[i]) for i, w in PRICES[double]]
    assert rows[3][-1] == mask(B) and rows[4][-1] == mask(A)
    unit = (360, 12)[double]
    bound = sum(w * d for _, w, d, _ in rows)
    assert bound == (5920, 200)[double]
    load = [sum(w for _, w, _, v in rows if v >> j & 1) for j in range(1669)]
    assert max(load) == unit
    # Rational equality on distances plus the two conditional demand rows.
    weights = FRACTIONS[double]
    denom = (36, 24)[double]
    assert set(weights).isdisjoint(absent | CORE) and max(weights.values()) == denom
    assert (
        min(
            sum(v for j, v in weights.items() if u >> j & 1) - residual[u] * denom
            for u in order
        )
        == 0
    )
    assert sum(weights.values()) * unit == bound * denom
    if double:
        rows.extend((i, 0, residual[order[i]], order[i]) for i in EXTRA)
    return {
        "unit": unit,
        "bound": bound,
        "denom": denom,
        "weights": sorted(weights.items()),
        "rows": [[i, w, d, hex(v)] for i, w, d, v in rows],
        "residuals": len(order),
    }


def exclude(rows):
    # A branch represents the first contributing pattern in the fixed order.
    # A pattern's remaining copies are distinct and may be used again.
    masks = [int(v, 16) for _, _, _, v in rows]
    prices = [w for _, w, _, _ in rows]
    patterns = Counter()
    for j in range(1669):
        pattern = tuple(i for i, u in enumerate(masks) if u >> j & 1)
        charge = sum(prices[i] for i in pattern)
        assert charge <= 12
        if charge >= 8:
            patterns[pattern] += 1
    calls = Counter()

    def visit(demand, available, k):
        calls[k] += 1
        slack = k * 12 - sum(a * b for a, b in zip(prices, demand, strict=True))
        assert slack >= 0
        rows = [i for i, d in enumerate(demand) if d]
        if not rows:
            return True
        if not k:
            return False
        options = [[] for _ in demand]
        counts = [0] * len(demand)
        active = {}
        for p, c in available.items():
            if sum(prices[i] for i in p if demand[i]) < 12 - slack:
                continue
            active[p] = c
            for i in p:
                if demand[i]:
                    options[i].append(p)
                    counts[i] += c
        if sum(active.values()) < k or any(counts[i] < demand[i] for i in rows):
            return False
        ax = min(rows, key=lambda i: len(options[i]))
        for p in options[ax]:
            count = active.pop(p)
            nxt = active.copy()
            if count > 1:
                nxt[p] = count - 1
            q = demand.copy()
            for i in p:
                q[i] = max(0, q[i] - 1)
            if visit(q, nxt, k - 1):
                return True
        return False

    assert not visit([d for _, _, d, _ in rows], patterns, 17)
    return {
        "positions": sum(patterns.values()),
        "patterns": len(patterns),
        "calls": sorted(calls.items()),
    }


def review(T, raw, arcs, data):
    results = []
    for name, s in (("pilot", PILOT), ("single", SINGLE), ("double", DOUBLE)):
        t.bt.verify(s, arcs)
        keys = sorted(s)
        programs = []
        failed = []
        lengths = Counter()
        depths = Counter()
        for ticket, V in sorted(data.items()):
            q, _ = t.bt.adaptive(V, keys, 5)
            if q is None:
                failed.append(ticket)
                continue
            used, h = t.bt.replay(V, q)
            assert set(used) <= s and h[-1][0] <= 5
            depths[h[-1][0]] += 1
            lengths.update(dict(h))
            if name != "pilot":
                programs.append([ticket, q])
        assert failed == ([36, 2147483684] if name == "pilot" else [])
        results.append(
            {
                "name": name,
                "keys": keys,
                "failed": failed,
                "depths": sorted(depths.items()),
                "lengths": sorted(lengths.items()),
                "trees": programs,
            }
        )
    union = sorted(SINGLE | DOUBLE)
    roots = [
        [a, q, sorted({w for _, w, _ in encode([(a, s, 1) for s in options], union)})]
        for (a, q), options in sorted(raw.items())
    ]
    return {
        "roots": roots,
        "positions": [[j, *[x.bit_length() - 1 for x in T[j]]] for j in union],
        "results": results,
    }


def run(stage, exe, T, raw, arcs, data):
    assert len(T) == 1669 and len(arcs) == 26395 and len(data) == 650
    if stage == "games":
        return games(data[HARD], exe)
    if stage == "prices":
        p1 = price(arcs, False)
        p2 = price(arcs, True)
        return {"single": p1, "double": p2, "exclusion": exclude(p2["rows"])}
    assert stage == "policies"
    return review(T, raw, arcs, data)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stage", choices=["games", "prices", "policies"], required=True)
    p.add_argument("--bin", type=Path)
    opt = p.parse_args()
    if opt.stage == "games" and not opt.bin:
        p.error("games requires --bin")
    T, raw, arcs, ids = t.tables()
    dump(
        run(opt.stage, opt.bin, T, raw, arcs, {r: t.bt.options(r, raw) for r in ids}),
        opt.out,
    )
