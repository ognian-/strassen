"""Campaign LXI. Support, topology and the price of retaining a marked reading."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import gcd
from pathlib import Path

from . import collapse_overlap
from .collapse_ranks import chern, coefficient, gram, matchings, panel


def determinant(raw):
    a = [list(r) for r in raw]
    d, sign = 1, 1
    for i in range(len(a) - 1):
        k = next((k for k in range(i, len(a)) if a[k][i]), None)
        if k is None:
            return 0
        if k != i:
            a[i], a[k] = a[k], a[i]
            sign = -sign
        for k in range(i + 1, len(a)):
            for l in range(i + 1, len(a)):
                a[k][l] = (a[k][l] * a[i][i] - a[k][i] * a[i][l]) // d
        d = a[i][i]
    return a[-1][-1] * sign


def smith_minor(a):
    prev = 1
    out = []
    for s in range(1, len(a) + 1):
        choices = list(combinations(range(len(a)), s))
        beat = gcd(
            *(
                determinant([[a[i][k] for k in J] for i in I])
                for I in choices
                for J in choices
            )
        )
        out.append(beat // prev)
        prev = beat
    return out


def layouts(n, k):
    for cuts in combinations(range(k + n - 1), n - 1):
        spots = (-1, *cuts, k + n - 1)
        yield tuple(spots[i + 1] - spots[i] - 1 for i in range(n))


def deletion():
    p = list(matchings(range(6)))
    label = [(0, *pair) for pair in combinations(range(1, 6), 2)]
    a = [[coefficient(w, J) for w in p] for J in label]
    assert len(set(map(tuple, a))) == 10
    basis = {
        sum(1 << j for j in block): abs(determinant([a[i] for i in block]))
        for block in combinations(range(10), 5)
    }
    index = [gcd(*(c for b, c in basis.items() if not b & ~m)) for m in range(1024)]
    result = []
    cache = {}
    for mode in ("rational", "binary", "integral"):
        bad = {
            "rational": lambda x: x == 0,
            "binary": lambda x: x % 2 == 0,
            "integral": lambda x: x != 1,
        }[mode]
        maximal = tuple(
            m
            for m, x in enumerate(index)
            if bad(x)
            and all(not bad(index[m | 1 << j]) for j in range(10) if not m >> j & 1)
        )
        if maximal not in cache:
            complements = [
                tuple(i for i in range(10) if not m >> i & 1) for m in maximal
            ]
            trials = []
            for losses in range(3):
                for n in range(5 + losses, 16):
                    count = 0
                    first = None
                    for a0 in layouts(10, n):
                        if all(sum(a0[j] for j in b) > losses for b in complements):
                            count += 1
                            if first is None:
                                first = a0
                    if count:
                        trials.append([n, count, first])
                        break
                assert len(trials) == losses + 1
            cache[maximal] = trials
        result.append([mode, maximal, cache[maximal]])
    return {
        "columns": p,
        "labels": label,
        "rows": a,
        "minor_histogram": dict(Counter(basis.values())),
        "panel_indices": dict(Counter(index)),
        "prices": result,
        "gram_smith": smith_minor([[2 * x for x in row] for row in gram(a)]),
    }


def pricing(deleted):
    maximal = deleted["prices"][2][1]
    bad = [{i for i in range(10) if not m >> i & 1} for m in maximal]
    four = [b for b in bad if len(b) == 4]
    assert len(four) == 15 and all(len(b) in (4, 6) for b in bad)
    assert all(sum(i in b for b in four) == 6 for i in range(10))
    assert all(
        sum({i, j}.issubset(b) for b in four) == 2
        for i, j in combinations(range(10), 2)
    )
    hits = {
        n: [
            x
            for x in combinations(range(10), n)
            if all(b.intersection(x) for b in four)
        ]
        for n in (3, 4)
    }
    assert not hits[3] and hits[4]
    choices = [(), hits[4][0], (0, 1, 2, 4, 5, 7), tuple(range(9))]
    prices = []
    for d in range(1, 129):
        q, r = divmod(d, 4)
        support = choices[r] if d != 1 else tuple(range(5, 10))
        c = [q + int(i in support) for i in range(10)]
        assert max(c) <= 32
        assert min(sum(c[i] for i in b) for b in bad) == d
        prices.append(sum(c))
    return {
        "fours": [sorted(b) for b in four],
        "number_minimal_hits": len(hits[4]),
        "supplemental": choices,
        "fixed": prices,
    }


def pencil(m):
    d = 2 * m

    def vectors(pair):
        return [
            tuple(sum(x[k] for x in pair) - d * r[k] for k in range(2)) for r in pair
        ]

    def measured(pair):
        return [tuple(x) for x in vectors(pair)]

    def test(tables):
        for n in range(d + 1):
            passed = []
            for take in combinations(range(d), n):
                omitted = set(range(d)).difference(take)
                if all(len({table[i] for i in omitted}) <= 1 for table in tables):
                    passed.append(take)
            if passed:
                return {"bought": n, "count": len(passed), "first": passed[0]}
        raise AssertionError

    readings = [
        measured([(int(i < m), i + 1 if (k >> (i // m)) & 1 else 0) for i in range(d)])
        for k in range(4)
    ]
    assert all(
        [x[0] for x in table] == [x[0] for x in readings[0]] for table in readings
    )
    return {
        "m": m,
        "named": [test([t]) for t in readings],
        "hidden": test(readings[1:3]),
        "observed": readings[0],
        "witness": readings[-1],
        "residual_norm": str(Fraction(2 * (d * d - 4 * d + 5) * d - 4, d)),
        "outside_norm": 2 * ((1 - (1 - d) ** 4) // d - (2 - d)),
    }


def smoothings():
    E = chern(6, 4)
    Y = chern(5, 4)
    Z = chern(5, 4, 2)
    chain = [E, 2 * Y + Z, 2 * Y, 2 * Y, E]
    assert sum(chain) - 8 * Y == chern(7, 4, 2)

    def split(a, b):
        W = chern(7, 4, a, b, a + b)
        meet = chern(7, 4, a, b)
        assert W - 2 * meet == chern(7, 4, a + b) - chern(7, 4, a) - chern(7, 4, b)
        return a, b, W, meet, W - 2 * meet

    moves = {}

    def compute(t):
        if isinstance(t, int):
            return t, (0, 0, 0)
        a, b = [compute(x) for x in t]
        q = moves[str(t)] = split(a[0], b[0])
        result = tuple(i + j + k for i, j, k in zip(q[2:], a[1], b[1]))
        return a[0] + b[0], result

    trees = [
        (((1, 2), 3), 4),
        ((1, (2, 3)), 4),
        (1, ((2, 3), 4)),
        (1, (2, (3, 4))),
        ((1, 2), (3, 4)),
    ]
    summaries = [compute(t)[1] for t in trees]
    assert len({s[2] for s in summaries}) == 1
    assert len({s[0] for s in summaries}) > 1
    assert len({s[1] for s in summaries}) > 1
    return {
        "components": chain,
        "double_locus": 4 * Y,
        "smooth": sum(chain) - 8 * Y,
        "moves": moves,
        "trees": trees,
        "corrections": summaries,
    }


def contact():
    # Normalized cap flux, using a moving cut and a constant two-sided comparison.
    def flux(c, north):
        f = Fraction(15, 8) * (Fraction(8, 15) - c + 2 * c**3 / 3 - c**5 / 5)
        return f if north else f - 2

    cap = []
    for a in map(Fraction, (Fraction(5, 4), Fraction(3, 2), 2)):
        moving = (1 + 1 / a) / 2
        fixed = Fraction(3, 5)
        cap.append(
            {
                "a": str(a),
                "s2": str((a * a - 1) / 6),
                "moving": str(moving),
                "cap": str(flux(moving, True)),
                "fixed": str(flux(fixed, fixed > 1 / a)),
                "moving_derivative_a": str(
                    Fraction(15, 16) * (1 - moving * moving) ** 2 / a**2
                ),
            }
        )
    logs = (Fraction(1, 3), -Fraction(1, 3), Fraction(1, 3))
    assert logs[0] - logs[1] + logs[2] == 1
    return {
        "sphere": cap,
        "cech_log": [str(a) for a in logs],
        "circle": [
            [m, str(r), str(m - m * r * r / (1 + r * r)), str(-m * r * r / (1 + r * r))]
            for m in (1, 2, 3)
            for r in map(Fraction, (Fraction(1, 2), 1, 2))
        ],
    }


def grid(m):
    n = m**7
    # Differences e_child-e_parent along a tree, consuming charges from leaves first.
    b = [-1] * n
    b[-1] += n
    flows = Counter()
    for i in range(n - 1, 0, -1):
        p = i
        step = 1
        while p % m == 0:
            p //= m
            step *= m
        flows[step] += abs(b[i])
        b[i - step] += b[i]
    assert b[0] == 0
    return {
        "m": m,
        "slots": n,
        "marked": n - 1,
        "flow_l1": dict(flows),
        "ambient_order": m,
        "normal_half_order": (n // gcd(n, n // 2) if m % 2 == 0 else None),
        "node_pairing": -n,
    }


def run():
    from .collapse_kummer import bounds, check

    d = deletion()
    return {
        "rank_and_braid": panel(),
        "deletion": d,
        "pricing": pricing(d),
        "pencil": [pencil(m) for m in range(2, 7)],
        "smoothings": smoothings(),
        "grid": [grid(m) for m in (1, 2, 3, 4)],
        "overlaps": collapse_overlap.records(),
        "contact": contact(),
        "kummer": check(),
        "bounds": bounds(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
