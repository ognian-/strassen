"""Independent packed-term verifier for the closed insertions at greedy stalls."""

import json
from collections import Counter
from functools import cache
from pathlib import Path

NEG = 1 << 21
FILE = Path(__file__).with_name("_returns.json")
BEFORE = FILE.parent.parent / "fiftythree" / "_loans.json"


def catalog():
    small = []
    for i in range(9):
        small.append((-(i + 1),))
        for j in range(i + 1, 9):
            small.extend((-(i + 1), a * (j + 1)) for a in [-1, 1])

    def vec(x):
        return tuple(int(i in x) - int(-i in x) for i in range(1, 10))

    root = sorted(map(vec, small))
    return root + [tuple(-x for x in x0) for x0 in root]


F = catalog()
FI = {t: j for j, t in enumerate(F)}
COL = [tuple(abs(v) for v in x) for x in F]
assert len(FI) == 162


def factor(x, j):
    return x >> (7 * j) & 127


def pack(v):
    a, b, c = v
    i, j, k = (
        FI[tuple(int(x in y) - int(-x in y) for x in range(1, 10))] for y in (a, b, c)
    )
    assert i < 81 and j < 81
    return i | j << 7 | (k % 81) << 14 | (k // 81) << 21


@cache
def column(x):
    return tuple(COL[factor(x, j)] for j in range(3))


@cache
def axis(a, b, u):
    """Check all signs by doing the addition in the differing vector."""
    (i,) = [j for j in range(3) if factor(a, j) != factor(b, j)]
    assert (a ^ u) & (NEG - 1) & ~(127 << (7 * i)) == 0
    x, y, v = (F[factor(t, i) + 81 * (t >> 21)] for t in (a, b, u))
    assert tuple(i0 + j for i0, j in zip(x, y)) == v
    assert len({column(t) for t in (a, b, u)}) == 3
    return i


def source():
    raw = json.loads(BEFORE.read_text())
    V = list(map(pack, raw["values"]))
    return {
        int(i): [(k, l, V[x], V[y], V[z]) for k, l, x, y, z in w]
        for i, w in raw["words"].items()
    }


def label(n, a, b, c):
    return (a, b, c) if n == 2 else (b, c, a)


def sides(q):
    n, a, b, c = q
    assert n in (1, 2)
    return ((a, b), (c,)) if n == 2 else ((a,), (b, c))


def ledger(ops):
    cnt = Counter()
    for _, n, a, b, c in ops:
        x, y, u = label(n, a, b, c)
        axis(x, y, u)
        cnt[min(x, y), max(x, y), u] += 1 if n == 2 else -1
    return {p: w for p, w in cnt.items() if w}


def balances(r):
    values = Counter()
    sums = Counter()
    for (a, b, u), w in r.items():
        j = axis(a, b, u)
        values[j, a] += w
        values[j, b] += w
        sums[j, u] += w

    def stats(x):
        assert all(sum(x[i, v] for i in range(3)) == 0 for _, v in x)
        return [sum(abs(m) for (j, _), m in x.items() if j == i) for i in range(3)]

    return [len(r), sum(map(abs, r.values())), stats(values), stats(sums)]


def decode(pairs, k, e):
    assert 1 <= abs(e) <= len(pairs)
    a, b, u = pairs[abs(e) - 1]
    return (k, 2, a, b, u) if e > 0 else (k, 1, u, a, b)


def history(live, protect, T, W, closed=None):
    """Every occupied unsigned column has exactly one holder.

    closed maps a starting index in W to the index immediately following
    a closed insertion. A block must preserve inventory, debt and position.
    """
    closed = closed or {}
    h = set(live)
    protect = set(protect)
    C = set(map(column, h))
    assert len(C) == len(h) == 25
    d = Counter()
    peak = len(h)
    debt = 0
    i = 0
    records = []
    slots = []
    start = None

    def legal(q):
        a, b = sides(q)
        return h.issuperset(a) and not (set(map(column, b)) & (C - set(map(column, a))))

    def execute(q):
        nonlocal peak
        assert legal(q)
        a, b = sides(q)
        axis(*label(*q))
        h.difference_update(a)
        h.update(b)
        C.difference_update(map(column, a))
        C.update(map(column, b))
        assert len(h) == len(C)
        peak = max(peak, len(h))

    def advance():
        nonlocal i
        while i < len(T) and legal(T[i]):
            execute(T[i])
            i += 1

    for j, (k, *q) in enumerate(W):
        advance()
        assert k == i
        if j in closed:
            assert start is None
            start = (j, i, h.copy(), d.copy())
        if start is None:
            slots.append((i, sorted(h), sorted(d.elements())))
        n = q[0]
        x, y, u = label(*q)
        assert not {x, y} & protect
        if n == 2:
            assert i < 16 and not d[x] and not d[y]
            want, give = sides(T[i])
            assert not {x, y}.intersection(want)
            if j:
                assert not h.issuperset(want)
            else:
                assert i == 1 and h.issuperset(want)
                assert {column(x), column(y)}.intersection(map(column, give))
            d[u] += 1
        else:
            assert d[u] > 0
            d[u] -= 1
            if d[u] == 0:
                del d[u]
        execute(q)
        debt = max(debt, d.total())
        if start and j + 1 == closed[start[0]]:
            s, idx, hh, dd = start
            assert (idx, hh, dd) == (i, h, d)
            records.append(
                [s, i, j + 1 - s, sorted({axis(*label(*t[1:])) for t in W[s : j + 1]})]
            )
            start = None
    advance()
    assert start is None and len(records) == len(closed)
    assert i == len(T) == 16 and not d and len(h) == 31 and peak == 31
    return {
        "peak": peak,
        "debt": debt,
        "terminal": sorted(h),
        "slots": slots,
        "records": records,
    }


def insert(base, L, pairs, reverse=False):
    at = {}
    for i, V in L:
        assert 1 <= i < len(base) and V
        at.setdefault(i, []).append(V)
    W = []
    marks = {}
    for i, q in enumerate(base):
        for v in at.get(i, []):
            marks[len(W)] = len(W) + len(v)
            e = (-x for x in reversed(v)) if reverse else v
            W.extend(decode(pairs, q[0], x) for x in e)
        W.append(q)
    return W, marks


def from_inputs(entry, i):
    a, b = entry["signs"][str(i)]
    fixed = entry["standard"]
    T = list(fixed[:6] + fixed[8:])
    T.insert(a, fixed[6])
    T.insert(b, fixed[7])
    return entry["live"], entry["protected"], T


def normalize(t):
    k, n, *_ = t
    a, b, u = label(*t[1:])
    return k, n, min(a, b), max(a, b), u
