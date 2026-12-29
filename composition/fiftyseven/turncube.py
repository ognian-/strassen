"""A signed cycle contribution on complete and conditionally completed trails."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod

from . import _turnmatrix as tm
from ._turnmatrix import old


def compact(h, alphabet):
    def go(w):
        if len(w) == h:
            yield w
        else:
            for a in alphabet:
                if not w or a != w[-1]:
                    yield from go(w + (a,))

    yield from go(())


def groups(h, alphabet):
    H = defaultdict(list)
    for w in compact(h, alphabet):
        for p in combinations([a for a in alphabet if w.count(a) >= 2], 3):
            for fixed in (False, True):
                paths = tm.edges(w, p if fixed else None)
                H[fixed, p, paths].append(w)
    return H


def materialize(board, active, mode):
    for w in board:
        support = [[j for j, x in enumerate(w) if x == b] for b in active]
        for z in product(*support):
            v = (*w, 0)
            yield tuple((old.forecast(v[i - 1], w[i], mode), v[i + 1]) for i in z)


def law(table, active):
    D, g, I, O = table
    a, b, c = active
    w = prod(I[i].total() * (I[i].total() - 1) for i in active)
    choices = [sorted((q, u) for q in I[i] for u in O[i] if u) for i in active]
    for cells in product(*choices):
        (q, u), (r, v), (s, t) = cells
        x, y = g[a, b][u, r], g[b, a][v, q]
        h, k = g[b, c][v, s], g[c, b][t, r]
        l, m = g[c, a][t, q], g[a, c][u, s]
        z = -(x * h * l + y * k * m)
        if z:
            yield (
                cells,
                Q(z, w * D**3),
                [int(bool(x * y)), int(bool(h * k)), int(bool(l * m))],
                [x, h, l, y, k, m],
            )


def observed(records):
    a, b, c = zip(*records, strict=True)
    total = len(a)
    A, B, C = map(Counter, (a, b, c))
    X, Y, Z = [Counter(zip(f, g, strict=True)) for f, g in [(a, b), (b, c), (c, a)]]
    all3 = Counter(records)
    for i, j, k in product(A, B, C):
        if not i[1] * j[1] * k[1]:
            continue
        z = (
            all3[i, j, k] * total**2
            + 2 * A[i] * B[j] * C[k]
            - total * (A[i] * Y[j, k] + B[j] * Z[k, i] + C[k] * X[i, j])
        )
        if z:
            yield (
                (i, j, k),
                Q(z, total**3),
                [
                    int(X[i, j] * total != A[i] * B[j]),
                    int(Y[j, k] * total != B[j] * C[k]),
                    int(Z[k, i] * total != C[k] * A[i]),
                ],
            )


def report(wanted, rows, active, cells, k, vector, sign):
    hist = Counter(
        "".join(str(int(v == p)) for v, p in zip(z, cells, strict=True)) for z in rows
    )
    return {
        "first": wanted[0],
        "collapsed": len(wanted),
        "active": active,
        "choices": cells,
        "third": str(k),
        "zero": vector.count(0),
        "directed": sign,
        "population": len(rows),
        "binary": dict(sorted(hist.items())),
    }


def short(h, alphabet):
    classes = groups(h, alphabet)
    seen = {}
    totals = Counter()
    for (fixed, active, paths), w in classes.items():
        for mode in (1, 2):
            rows = list(materialize(w, active, mode))
            table = tm.rectangular(paths, active, mode)
            law0 = {cells: (k, x, s) for cells, k, x, s in law(table, active)}
            real = {cells: (k, x) for cells, k, x in observed(rows)}
            assert {a: (k, x) for a, (k, x, _) in law0.items()} == real
            key = f"{int(fixed)}.{mode}."
            totals[key + "boards"] += 1
            totals[key + "rows"] += len(rows)
            for cells, (k, x, v) in law0.items():
                target = key + str(x.count(0))
                totals[target] += 1
                if target not in seen:
                    seen[target] = report(w, rows, active, cells, k, x, v)
    return {
        "length": h + 3,
        "alphabet": alphabet,
        "counts": dict(sorted(totals.items())),
        "first": dict(sorted(seen.items())),
    }


def run(times, inputs):
    return [
        short(h, tuple(range(1, n + 1)))
        for n, h in [(3, 6), (3, 7), (3, 8), (3, 9), (4, 7)]
    ]
