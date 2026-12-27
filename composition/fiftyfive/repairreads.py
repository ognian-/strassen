"""Pay for fresh triples after seeing a possibly corrupted tree response."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

import numpy as np

from ..fiftyfour.spr import LEAVES
from ..fortyseven.common import get
from .crossedits import FOREST, JOINT, branch, direct, nni, panel, regraft, swaps

REQUIRES = ("crossedits",)


def reduced():
    changes = sorted(
        set.union(*(set(t) for t in FOREST))
        - set.intersection(*(set(t) for t in FOREST))
    )
    heads = {}
    for q in sorted(LEAVES):
        heads.setdefault(tuple(int(bool(t & q)) for t in changes), q)
    tips = sorted(heads.values())
    book = panel()
    T = [
        (a, b, c)
        for a, b in combinations(tips, 2)
        for c in tips
        if c not in (a, b) and (a, b, c) not in book
    ]
    U = sum(tips)

    @cache
    def root(mask):
        return sum(
            1 << j
            for j, (a, b, c) in enumerate(T)
            if mask & a and mask & b and not mask & c
        )

    @cache
    def contribution(mask):
        return direct({mask}, book) & JOINT, root(mask & U)

    tbl = defaultdict(set)
    for i, S in enumerate(FOREST):
        for f in (swaps, nni, regraft, branch, lambda t: branch(t, False)):
            for e, R in f(S):
                if R in FOREST:
                    continue
                x = y = 0
                for h in R:
                    a, b = contribution(h)
                    x |= a
                    y |= b
                tbl[i, x].add(y)
    return tips, T, tbl


def indices(h):
    while h:
        b = h & -h
        h ^= b
        yield b.bit_length() - 1


def necessary(v, m):
    # A column is the set of pair obligations it distinguishes.
    b = (m + 7) // 8
    Z = np.frombuffer(
        b"".join(x.to_bytes(b, "little") for x in v), dtype=np.uint8
    ).reshape(len(v), b)
    P = np.unpackbits(Z, axis=1, bitorder="little")[:, :m]
    W = np.packbits(P.T, axis=1, bitorder="little")
    spots = defaultdict(list)
    for i, row in enumerate(W):
        spots[int.from_bytes(row.tobytes(), "little")].append(i)
    return {s: ids for s, ids in spots.items() if s}


# Incumbents found on the compressed separating masks. Only the exact
# coverage tests below and a four-row inequality enter the proof.
HARD = {
    36: [754, 1448, 1592, 1103, 315],
    16388: [1131, 1061, 811, 770, 722, 921],
    16420: [753, 1549, 1630, 952, 1425],
    2147483684: [416, 511, 1451, 1146, 317],
    4294983684: [1425, 1341, 1078, 462, 629, 1132, 1075, 1299],
    4429201412: [266, 1341, 271, 308],
    17179869232: [925, 1243, 1168, 1311, 1634],
}


def complete(v, m):
    keys = necessary(v, m)
    active = [
        sum(1 << j for j, n in enumerate(v.values()) if n == t) for t in (1, 2, 3)
    ]
    result = []
    while any(active):
        a, b, c = active
        score = max(
            (
                (q & (a | b | c)).bit_count(),
                (q & c).bit_count(),
                (q & b).bit_count(),
                -t[0],
                q,
            )
            for q, t in keys.items()
        )
        assert score[0]
        q = score[-1]
        result.append(keys[q].pop(0))
        if not keys[q]:
            del keys[q]
        active = [(a & ~q) | (b & q), (b & ~q) | (c & q), c & ~q]
    return result


def verify(order, demands):
    assert len(set(order)) == len(order)
    q = sum(1 << i for i in order)
    assert all((q & x).bit_count() >= n for x, n in demands.items())


def histories(tbl, m):
    by = defaultdict(list)
    for k, q in sorted(tbl):
        by[q].append((k, q))
        for i in indices(JOINT):
            by[q ^ 1 << i].append((k, q))
    edges = {}
    for a, b in combinations(sorted(tbl), 2):
        n = (a[1] ^ b[1]).bit_count()
        if a[0] == b[0] or n > 2:
            continue
        X = {x ^ y for x in tbl[a] for y in tbl[b]}
        assert min(z.bit_count() for z in X) >= 3 - n
        edges[a, b] = X
    book = {}
    for r, V in sorted(by.items()):
        labels = {i for i, x in V}
        if len(labels) <= 1:
            continue
        demands = {}
        for a, b in combinations(V, 2):
            if a[0] == b[0]:
                continue
            n = 1 + (a[1] == r) + (b[1] == r)
            for x in sorted(edges[a, b]):
                demands[x] = max(n, demands.get(x, 0))
        book[r] = HARD[r] if r in HARD else complete(demands, m)
        verify(book[r], demands)
        if r == 4294983684:
            ids = sorted(demands)
            dual = [ids[i] for i in (0, 6, 30, 426)]
            overlap = Counter(j for row in dual for j in indices(row))
            assert [demands[r] for r in dual] == [2, 3, 3, 2]
            assert {j: n for j, n in overlap.items() if n > 1} == {1341: 2, 1425: 2}
            union = dual[0] | dual[1] | dual[2] | dual[3]
    fixed = {}
    for (a, b), rows in edges.items():
        for h in rows:
            fixed[h] = max(fixed.get(h, 0), 3 - (a[1] ^ b[1]).bit_count())
    (last,) = [r for r in fixed if not r & union]
    assert fixed[last] == 1 and max(map(len, book.values())) == 8
    trial = complete(fixed, m)
    for k in reversed(trial.copy()):
        q = sum(1 << i for i in trial if i != k)
        if all((q & x).bit_count() >= n for x, n in fixed.items()):
            trial.remove(k)
    verify(trial, fixed)
    return book, fixed, [hex(r) for r in [*dual, last]], trial


def run(times, inputs):
    z = get("crossedits", inputs)
    tips, T, tbl = reduced()
    assert set(tbl) == {(k, q) for k, q, *_ in z["classes"]}
    book, fixed, witnesses, trial = histories(tbl, len(T))
    return {
        "orders": [t.bit_length() - 1 for t in tips],
        "questions": len(T),
        "dual": witnesses,
        "blind": trial,
        "signatures": sum(map(len, tbl.values())),
        "pairs": len(fixed),
        "agenda": sorted(book.items()),
        "lengths": sorted(Counter(map(len, book.values())).items()),
    }
