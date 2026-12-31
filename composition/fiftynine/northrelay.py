"""Minimum disclosure partitions preserving the exact fair decision depth."""

import json
from functools import cache

from .ringshift import action, bit, branches, mask, rise

REQUIRES = ("ringshift",)


def solve(D):
    # A complete schedule is a tuple in breadth-first order. At a fixed
    # date retain only the largest sets with a common service schedule.
    K = []
    for x in sorted(D, key=lambda x: (-x.bit_count(), x)):
        if not any((y & x) == x for y in K):
            K.append(x)
    X = 0
    for x in K:
        X |= x

    @cache
    def cover(s):
        if not s:
            return ()
        t = min((tuple(x for x in K if x >> i & 1) for i in rise(s)), key=len)
        return min(((x, *cover(s & ~x)) for x in t), key=lambda q: (len(q), q))

    chosen = cover(X)
    return [len(K), [[D[x], x] for x in chosen]]


def partitions(rows):
    vals = {tuple(F): m for _, F, _, m in rows}
    keys = sorted(vals)
    bydepth = [{}, {}, {}]
    tails = {}
    symbols = {k for k in vals.values() if k.bit_count() == 1}
    assert symbols == {128, 4096}

    def extend(sheet, history):
        L = {}
        for j, cells in sheet.items():
            local = [()]
            for F in cells:
                r = (vals[F] if not history else bit(F)[1]) or 32768
                local = [(*z, i) for z in local for i in rise(r)]
            for choices in local:
                L.setdefault(choices, []).append(j)
        for group, I in L.items():
            h = (*history, group)
            union = sum(1 << j for j in I)
            bydepth[len(history)].setdefault(union, h)
            if len(h) == 3 and h[0][0] in (7, 12):
                tails.setdefault(history, {}).setdefault(union, h)
            if len(h) < 3:
                child = {
                    j: tuple(
                        B
                        for F, i in zip(sheet[j], group, strict=True)
                        for B in branches(F, i)
                    )
                    for j in I
                }
                extend(child, h)

    extend({j: (F,) for j, F in enumerate(keys)}, ())
    reports = []
    for D in bydepth:
        k, X = solve(D)
        assert all(any(v >> j & 1 for _, v in X) for j in range(len(keys)))
        pref = [len({h[: i + 1] for h, _ in X}) for i in range(len(X[0][0]))]
        reports.append([len(D), k, pref, X])
    # Force the two first addresses. A second-date schedule covers
    # precisely the union of all its third-date refinements.
    prefixes = {}
    parents = {}
    for h, subsets in tails.items():
        addr = 0
        for u in subsets:
            addr |= u
        prefixes.setdefault(addr, h)
        parents[h] = addr
    W = (1 << len(keys)) - 1
    count = len(solve(prefixes)[1])
    assert count >= len(reports[1][3])
    optimum = len(reports[2][3])
    best = []
    seen = set()

    def search(W, chosen):
        nonlocal best
        if chosen in seen or len(best) == optimum:
            return
        seen.add(chosen)
        if not W:
            assert len(chosen) == count
            M = {x: H for h in sorted(chosen) for x, H in tails[h].items()}
            final = solve(M)[1]
            if not best or len(final) < len(best):
                best = final
            return
        if len(chosen) >= count:
            return
        moves = min(
            ([h for h, z in parents.items() if z >> i & 1] for i in rise(W)), key=len
        )
        for h in sorted(moves, key=lambda h: -(W & parents[h]).bit_count()):
            search(W & ~parents[h], chosen | {h})

    search(W, frozenset())
    assert best
    return reports, [count, len(best), len(seen), best]


def conceal(rows, roots):
    # Actual first site is public and the cuts are disclosed after two
    # replies. Only a wholly constant column can stop for free.
    outcomes = []
    for i in roots:
        total = 125 * 32768
        addr = []
        for t in (0, 1):
            C = [branches(tuple(F), i)[t] for _, F, _, _ in rows]
            a = [
                (sum(action(G, j) if mask(G) else 32768 for G in C), j)
                for j in range(15)
                if j != i
            ]
            cost, j = min(a) if any(mask(G) for G in C) else (0, 15)
            total += cost // 2
            addr.append(j)
        outcomes.append([total, i, addr])
    return min(outcomes)


def run(times=None, inputs=None):
    if inputs is None:
        from ..campaign59 import ARCHIVE as inputs
    ledgers = json.loads((inputs / "ringshift.json").read_text())["north"]
    assert ledgers[0]["rows"] == ledgers[1]["rows"] == ledgers[2]["rows"]
    marks = []
    for p in (1, 4):
        rows = ledgers[p - 1]["rows"]
        result, nested = partitions(rows)
        chosen = conceal(rows, range(15) if p == 1 else [12])
        marks.append({"depths": result, "nested": nested, "concealed": chosen})
    return marks
