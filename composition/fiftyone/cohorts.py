"""Paired prefixes, new labelled trees and the A27 acquisition ledger."""

import functools
import operator
from collections import Counter
from itertools import combinations

from .common import past


def phylo():
    bank = past(49, "pins")[-1][-1][-1]
    forest = [[[*t[1]] for t in p["trees"]] for p in past(43, "pins").values()]
    forest += [[t[1] for t in s] for s in past(44, "pins")["trees"]]
    mask = max(forest[0][0], key=int.bit_count)
    assert mask.bit_count() == 95
    leaves = [1 << i for i in range(mask.bit_length()) if 1 << i & mask]

    def profile(T):
        def query(q):
            if type(q) == int:
                return q in T
            a, b, c = q
            return any(a & t and b & t and not c & t for t in T)

        return sum(1 << j for j, q in enumerate(bank) if query(q))

    def score(F):
        z = [profile(T) for T in F]
        return [z, min((a ^ b).bit_count() for a, b in combinations(z, 2))]

    original = list(map(score, forest))
    assert min(t[1] for t in original) >= 3

    from ..fortyfive.pins import cover

    hist = Counter()
    first = None
    examples = []
    for f, G in enumerate(forest):
        tests = []
        for i, T in enumerate(G):
            V = set(T) | set(leaves)
            for x in sorted(T):
                y = min(
                    (y for y in T if x != y and x & y == x),
                    key=int.bit_count,
                    default=None,
                )
                if y is None:
                    continue
                kids = sorted(v for v in V if v != x and v & x == v and x ^ v in V)
                if len(kids) != 2:
                    continue
                for t in kids:
                    z = t | (x ^ y)
                    H = [set(w) for w in G]
                    H[i].remove(x)
                    H[i].add(z)
                    assert all(a & b in (0, a, b) for a, b in combinations(H[i], 2))
                    val = score(H)[1]
                    hist[val] += 1
                    if val < 3:
                        first = first or [f, i, x, y, z, val]
                        tests.append([u.copy() for u in H])
        examples.append(tests)
    train = [[set(t) for t in G] for G in forest[:-1]] + functools.reduce(
        operator.iadd,
        [
            [[u.copy() for u in H] for H in s if len(set(map(frozenset, H))) == len(H)][
                :3
            ]
            for s in examples[:-1]
        ],
        [],
    )
    for G in train:
        for U, V in combinations(G, 2):
            if len(U ^ V) >= 3:
                continue
            a, b = next(iter(U - V)), next(iter(V - U))
            if a & b and a & ~b and b & ~a:
                q = [v & -v for v in (a & b, a & ~b, b & ~a)]
                if q not in bank:
                    bank.append(q)
    for G in train:
        for t in G:
            t.update(
                -j - 1
                for j, q in enumerate(bank)
                if type(q) != int and profile(t) >> j & 1
            )
    choose = cover(train, 3)
    if choose:
        bank[:] = [bank[-x - 1] if x < 0 else x for x in choose[2]]
    return {
        "original": original,
        "counts": hist,
        "first": first,
        "edits": list(map(len, examples)),
        "new": bank if choose else None,
        "held": [score(forest[-1])[1], Counter(score(t)[1] for t in examples[-1])],
    }


def owner():
    from ..fifty.continuation import get, packs

    P = [x for x, *_ in past(41, "readers")["plan"]]
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    T = set(get("pins")["best"][3])
    assert len(set(P)) == len(P)
    rows = []
    for j, x in enumerate(P):
        if x not in T | F[73]:
            continue
        forced = [i for i in range(74, len(F)) if F[i] & set(P) == {x}]
        assert len(forced) >= 2
        rows.append([j, x in T, forced])
    return rows


def run(times, inputs):
    from ..fifty.cohorts import founders

    return {
        "owner": owner(),
        "phylo": phylo(),
        "fallback": [
            [
                r,
                totals,
                sorted(
                    [
                        [
                            k,
                            *[
                                sum(t)
                                for t in zip(
                                    *(
                                        row[1:]
                                        for row in rows
                                        if row[0].split("-", 1)[1] == k
                                    )
                                )
                            ],
                        ]
                        for k in {row[0].split("-", 1)[1] for row in rows}
                    ]
                ),
            ]
            for r, totals, rows in founders()
        ],
    }
