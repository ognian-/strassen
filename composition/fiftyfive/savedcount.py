"""One early count before up to three domain failures, with a priced backup."""

from collections import Counter
from functools import cache, reduce
from itertools import combinations as choose
from operator import or_
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftyfour._counts import subs
from ..fiftyfour.thirdcount import restriction
from ..fiftythree.countcodes import build, reply
from ..fiftytwo.witness import domain


def pack(games):
    active = {}
    for i, (V, n, k, q, Z) in games.items():
        t = [j for j, x in enumerate(V) if q >> j & 1]
        assert n == 1024 and all(V[j].bit_count() <= 5 for j in t)
        C = {reduce(or_, g) & q for g in choose(Z, k)}
        C = [u for u in C if not any((u & v) == u for v in C if u != v)]
        if q not in C:
            active[i] = (
                [V[j] for j in t],
                sorted(sum((u >> j & 1) << l for l, j in enumerate(t)) for u in C),
            )
    pairs = Counter(
        tuple(i for i in v if i in active) for v in choose(sorted(games), 2)
    )
    E = sorted(set(pairs) - {()})
    assert len(E) == 21 and pairs[()] == 66 and sum(pairs.values()) == 153
    data = [len(active)]
    for i, (t, C) in active.items():
        x = sum(1 << j for j, u in enumerate(E) if i in u)
        data.extend((x, len(t), len(C), *t))
        for c in C:
            data.extend((c % (1 << 64), c >> 64))
    return E, [pairs[u] for u in E], " ".join(map(str, data))


def stocks(h):
    return [
        1023 ^ sum(3 << (2 * j) for j in range(5) if d >> j & 1)
        for d in range(32)
        if d.bit_count() == h
    ]


def direct(games):
    G = {i: restriction(g, 1023) for i, g in games.items()}

    @cache
    def aggregate(i, u, g):
        return sum(z for j, z in enumerate(G[i][0][u]) if g >> j & 1)

    @cache
    def permit(i, u, g, v):
        A, ok = G[i]
        x = aggregate(i, u, g)
        return all(ok(x & y) for y in A[v])

    @cache
    def catalog(u, C, kind):
        @cache
        def fee(b, d):
            if kind < 6:
                return b
            if kind < 8:
                return reply(
                    (1 << u.bit_count()) - 1,
                    ((1 << b) - 1) << (u.bit_count() - d),
                    kind == 7,
                )
            a = u.bit_count()
            n = len(
                {
                    (k, j)
                    for k, g in enumerate(C)
                    for x in range(a + 1)
                    if g >> min(x, 5) & 1
                    for j in range(max(0, x + d - a), min(x, d) + b - d + 1)
                }
            )
            return (n - 1).bit_length()

        return tuple(
            sorted(
                (fee(v.bit_count(), (u & v).bit_count()), v)
                for v in range(1024)
                if v != u
            )
        )

    @cache
    def optimum(e, u, C, kind, b):
        return next(
            (fee, v)
            for fee, v in catalog(u, C, kind)
            if v & b == v and all(permit(i, u, g, v) for i in e for g in C)
        )

    def check(e, u, C, kind, h, q, solo=None):
        rows = {}
        for g in [(i,) for i in C] if kind in (3, 4) else [C]:
            for x in (
                [solo]
                if solo is not None
                else [x for j in range(1, h + 1) for x in stocks(j)]
            ):
                b = x | (1 << q >> 1)
                val = optimum(e, u, g, 0 if kind < 6 else kind, b)
                rows.setdefault(1023 ^ x, []).append(val)
        return max(cost for r in rows.values() for cost, v in r), [
            [d, *[v for cost, v in r]] for d, r in rows.items()
        ]

    return check, permit


def controls(games, permit):
    # The paid peak-six schedule. Test several distinct clients using
    # actual counts on the live games. Test the tight reservation condition
    # with independent early and late masks, before any count compression.
    for j in range(5):
        for v in [814, 319] if j == 3 else [128]:
            assert not v & (3 << (2 * j))
            assert all(reply(576, v, k) + (1 if j == 3 else 3) == 6 for k in (0, 1))
            assert all(permit(i, 576, g, v) for i in games for g in (1, 2, 4))
    reservations = []
    for e in ((22, 137), (48, 137)):
        fixed = set()
        by_loss = [set() for _ in stocks(1)]
        for u in range(1024):
            groups = [
                {
                    domain(u) & domain(v)
                    for v in subs(x)
                    if u != v
                    and all(
                        permit(i, u, 1 << j, v)
                        for i in e
                        for j in range(min(5, u.bit_count()) + 1)
                    )
                }
                for x in stocks(1)
            ]
            if not all(groups):
                continue
            R = {0}
            for S, T in zip(groups, by_loss):
                T.update(S)
                R = {g | h for g in R for h in S}
            fixed.update(R)
        assert all(0 in T for T in by_loss)
        permit.cache_clear()
        reservations.append(
            [
                e,
                sorted(
                    i for i in fixed if not any(j != i and j & i == j for j in fixed)
                ),
            ]
        )
    return reservations


def run(times, inputs):
    t0 = perf_counter()
    games = build()
    E, weights, data = pack(games)
    with TemporaryDirectory() as path:
        exe = Path(path) / "budget"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_savedcount.cpp"),
                "-o",
                exe,
            ]
        )
        result = check_output([exe], input=data, text=True)
    A = np.fromstring(result, sep=" ", dtype=int).reshape(12, 3, 11, 21, 8)
    times["solve"] = perf_counter() - t0
    check, permit = direct(games)
    t0 = perf_counter()
    winners = {}
    ids = []
    for kind in range(11):
        for h in range(3):
            for q in range(11):
                for i, e in enumerate(E):
                    best, u, *C = A[kind, h, q, i].tolist()
                    if best == 99:
                        ids.append(-1)
                        continue
                    C = tuple(g for g in C if g)
                    assert check(e, u, C, kind, h + 1, q)[0] == best
                    ids.append(winners.setdefault((best, u, C), len(winners)))
    singles = []
    for h in range(3):
        for j, x in enumerate(stocks(h + 1)):
            for i, e in enumerate(E):
                best, u, *C = A[11, h, j, i].tolist()
                if best:
                    singles.append([e, 1023 ^ x])
                else:
                    check(e, u, tuple(g for g in C if g), 4, 0, 0, x)
    R = controls(games, permit)
    times["direct"] = perf_counter() - t0

    def hist(row, base=0):
        c = Counter({base: 66})
        for i, k in enumerate(row.tolist()):
            c[k] += weights[i]
        return sorted(c.items())

    B = A[..., 0]

    def separate(g):
        return np.minimum.reduce(
            [
                np.vectorize(lambda k, j=j: 99 if k == 99 else int(k).bit_length() + j)(
                    B[i]
                )
                for j, i in enumerate(g)
            ]
        )

    summary = []
    changes = []
    for h in range(3):
        prices = [
            B[0, h],
            B[:2, h].min(0),
            B[:3, h].min(0),
            B[[0, 3], h].min(0),
            B[[0, 3, 4], h].min(0),
            B[5, h],
            B[6, h],
            B[7, h],
            separate([0, 1, 2])[h],
            B[8:11, h].min(0),
            separate([0, 3, 4])[h],
        ]
        summary.append(
            [
                [
                    hist(x[0], int(j in (6, 7))),
                    hist(x[1:].min(0), int(j in (6, 7))),
                    x[1:].max(1).tolist(),
                ]
                for j, x in enumerate(prices)
            ]
        )
        for k, l in [(1, 3), (2, 4), (8, 9), (8, 10)]:
            for q, i in np.argwhere(prices[k] > prices[l]).tolist():
                rec = [
                    h + 1,
                    q - 1,
                    E[i],
                    k,
                    l,
                    int(prices[k][q, i]),
                    int(prices[l][q, i]),
                ]
                if l in (3, 4):
                    _m, u, *C = A[l, h, q, i].tolist()
                    C = tuple(g for g in C if g)
                    rec.extend([u, C, check(E[i], u, C, l, h + 1, q)[1]])
                changes.append(rec)
    return {
        "pairs": E,
        "multiplicity": weights,
        "summary": summary,
        "improvements": changes,
        "individual_failures": singles,
        "permissions": R,
        "keys": list(winners),
        "winner_index": ids,
    }
