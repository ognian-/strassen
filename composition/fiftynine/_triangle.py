"""Independent coordinate permutations, followed by intersections of position sets."""

from functools import cache
from itertools import combinations_with_replacement, permutations, product

import numpy as np

from ..fiftyeight.paired import decode, labels, mask, subsets

P = sorted(subsets(63, 2))
Q = sorted(subsets(63, 3))
G = []
for t in permutations(("cd", "eb", "fa")):
    table = dict(zip("cdebfa", "".join(t), strict=True))
    G.append({p: decode("".join(table[x] for x in labels(p))) for p in P + Q})
S = {p: mask(p) for p in P + Q}


@cache
def columns(n, k):
    pools = []
    V = np.array(
        [[int(bool(S[p] >> j & 1)) for j in range(9)] for p in range(64) if p in S],
        dtype=np.uint8,
    )
    lookup = {p: i for i, p in enumerate(sorted(S))}
    all_rows = np.array(list(combinations_with_replacement(P, n)), dtype=np.uint8)
    h = np.zeros((len(all_rows), 9), dtype=np.uint8)
    W = np.zeros((64, 9), dtype=np.uint8)
    for p in P:
        W[p] = V[lookup[p]]
    for j in range(n):
        h += W[all_rows[:, j]]
    for row in all_rows[h.min(axis=1) >= k]:
        t = tuple(map(int, row))
        if all(tuple(sorted(g[x] for x in t)) >= t for g in G):
            pools.append(t)
    charts = []
    for p in pools:
        local = [g for g in G if sorted(g[x] for x in p) == list(p)]
        for q in sorted(set(permutations(p))):
            if all(tuple(g[x] for x in q) >= q for g in local):
                charts.append(q)

    def obligations(c):
        return [sum((S[x] >> i & 1) << j for j, x in enumerate(c)) for i in range(9)]

    M = np.array(list(map(obligations, charts)), dtype=np.uint16)
    counts = np.array([i.bit_count() for i in range(2**n)], dtype=np.uint8)

    def req(a, r):
        return int.from_bytes(
            np.packbits(
                np.all(counts[M & a] >= r, axis=1), bitorder="little"
            ).tobytes(),
            "little",
        )

    one = [req(a, 1) if a.bit_count() >= k // 2 else 0 for a in range(2**n)]
    two = (
        [req(a, 2) if a.bit_count() >= k else 0 for a in range(2**n)] if k == 4 else []
    )
    return pools, charts, obligations, one, two


def nonzero(a):
    while a:
        b = a & -a
        yield b.bit_length() - 1
        a -= b


def cut(masks, filters):
    result = -1
    for a in masks:
        result &= filters[a]
        if not result:
            break
    return result


def canonical(cols):
    # First choose the best first column. At the second step sort
    # inside its fibers, and at the third inside the remaining ties.
    versions = [[tuple(g[x] for x in c) for g in G] for c in cols]
    lead = min(tuple(sorted(c)) for group in versions for c in group)
    candidates = []
    for i, group in enumerate(versions):
        for v in group:
            if tuple(sorted(v)) != lead:
                continue
            for j, others in enumerate(versions):
                if j == i:
                    continue
                for w in others:
                    key = tuple(y for x, y in sorted(zip(v, w, strict=True)))
                    if len(cols) == 2:
                        candidates.append((lead, key))
                    elif not candidates or key <= candidates[0][1]:
                        if candidates and candidates[0][1] > key:
                            candidates = []
                        zgroup = versions[3 - i - j]
                        candidates.append(
                            (
                                lead,
                                key,
                                min(
                                    tuple(
                                        a
                                        for x, y, a in sorted(zip(v, w, t, strict=True))
                                    )
                                    for t in zgroup
                                ),
                            )
                        )
    return min(candidates)


def enumerate_sets(k, n):
    pools, charts, obligations, one, two = columns(n, 2 ** (k - 1))
    seen = set()
    calls = 0
    pairs = 0
    for v in pools:
        mv = obligations(v)
        for i in nonzero(cut(mv, two if k == 3 else one)):
            w = charts[i]
            pairs += 1
            if tuple(sorted(w)) < v or any(
                v[j - 1] == v[j] and w[j] < w[j - 1] for j in range(1, n)
            ):
                continue
            if k == 3:
                mw = obligations(w)
                need = {a & b for a in mv for b in mw}
                if min(map(int.bit_count, need)) < 2:
                    continue
                inf = cut(need, one)
                if not inf:
                    continue
                options = (
                    (v, w, charts[j])
                    for j in nonzero(inf)
                    if tuple(sorted(charts[j])) >= tuple(sorted(w))
                    and all(
                        (v[l], w[l]) != (v[l - 1], w[l - 1])
                        or charts[j][l] >= charts[j][l - 1]
                        for l in range(1, n)
                    )
                )
            else:
                options = [(v, w)]
            for cols in options:
                if len(set(zip(*cols, strict=True))) < n:
                    continue
                calls += 1
                seen.add(canonical(cols))
    return sorted(seen), [len(pools), len(charts), pairs, calls, len(seen)]


@cache
def box(word):
    if not word:
        return 1
    step = 9 ** (len(word) - 1)
    r = box(word[1:])
    return sum(r << (i * step) for i in nonzero(S[word[0]]))


eligible = {p: tuple(q for q in Q if p & q == p) for p in P}


def leaves(cols):
    result = {}
    for p in zip(*cols, strict=True):
        for word in product(*(eligible[u] for u in p)):
            result[box(word)] = (p, word)
    return result


def contract(data, m):
    """Dominated columns and implied demands (including strict containment)."""
    full = (1 << m) - 1
    items = [(x, x) for x in data]
    while True:
        old = (len(items), full.bit_count())
        keep = []
        for a, key in sorted(items, key=lambda pair: -pair[0].bit_count()):
            if all(a & ~b for b, _ in keep):
                keep.append((a, key))
        need = {i: 0 for i in nonzero(full)}
        for j, (a, key) in enumerate(keep):
            for i in nonzero(a):
                need[i] |= 1 << j
        tests = []
        full = 0
        for i in sorted(need, key=lambda i: need[i].bit_count()):
            if all(b & ~need[i] for b in tests):
                tests.append(need[i])
                full |= 1 << i
        items = [(x & full, y) for x, y in keep if x & full]
        if old == (len(items), full.bit_count()):
            return full, items, tests


def sat_offer(cols, limit):
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Solver

    data = leaves(cols)
    _full, items, tests = contract(data, 9 ** len(cols))
    edges = [tuple(v + 1 for v in nonzero(t)) for t in tests]
    with Solver(name="cadical195", bootstrap_with=edges) as solver:
        solver.append_formula(
            CardEnc.atmost(
                lits=list(range(1, len(items) + 1)),
                bound=limit,
                encoding=EncType.seqcounter,
            )
        )
        if not solver.solve():
            return None
        ret = [
            data[items[x - 1][1]] for x in solver.get_model() if 1 <= x <= len(items)
        ]
        cover = 0
        for p, w in ret:
            cover |= box(w)
        assert len(ret) <= limit and cover.bit_count() == 9 ** len(cols)
        return ret
