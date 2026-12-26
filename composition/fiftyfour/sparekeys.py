"""Cumulative contacts on the physical boards and simultaneous versus separate losses."""

from collections import Counter

from ._renewal import prefix, surcharge
from ._seams import instances


def solve(L, X):
    return tuple(
        min(
            excess + max(value + X[b - n] for n, value in H if n <= b)
            for excess, H in L
        )
        for b in range(len(X))
    )


def prices(shape, a, U):
    k = max(j for j, x in enumerate(shape) if x)
    return ((8 - k) * U + a,) + (4 * U,) * 7


def repeat(A, shape, cycle, unit, b, kind):
    # A homogeneous order with a moving tariff. The next first price sets today's margin.
    X = (0,) * (b + 1)
    n = len(cycle)
    count = 0
    trace = []
    steps = max(8, (b + 1) * unit // sum(cycle) + 2)
    S = 0
    V = (cycle * steps)[:-1][::-1]
    capped = 0
    for h, total, K in prefix(V, b, unit):
        first = prices(shape, cycle[-(h + 1) % n], unit)
        p = prices(shape, cycle[-h % n], unit)[0] if h > 1 else None
        if h > 1:
            capped += min(unit, 2 * V[h - 2])
        c, L = A.choices(shape, first, unit, unit, p, kind)
        X = solve(L, X)
        if kind == "all":
            Y = tuple(surcharge(h, total, K, unit, i, 2) for i in range(b + 1))
        elif len(A.roots) == 1:
            Y = tuple(
                surcharge(h, total, K, unit, i, 2) - 11 * unit * min(h, i)
                for i in range(b + 1)
            )
        else:
            Y = tuple(
                min(i * unit, capped if kind == "one" else 2 * total)
                for i in range(b + 1)
            )
        assert Y == X, (kind, h, cycle, X, Y)
        S += c
        count += len(X)
        if h % n == 0:
            trace.append((S, *X))
    return trace, count


def run(times, inputs):
    result = []
    cycles = [(1, 3, 1), (3, 1, 1), (1,), (4,), (0, 1, 4, 0), (2, 0, 2), (4, 0, 0)]
    U = 4
    for start, shapes, A, n in instances(times, inputs):
        counts = A.check()
        histories = []
        N = 0
        early = Counter()
        examples = {}
        for shp in shapes:
            H = []
            for j, C in enumerate(cycles):
                traces = []
                for mode in ("all", "one", "split"):
                    table, tests = repeat(A, shp, C, U, 6, mode)
                    N += tests
                    traces.append(table)
                assert (
                    [v[0] for v in traces[0]]
                    == [v[0] for v in traces[1]]
                    == [v[0] for v in traces[2]]
                )
                H.append(traces)
            histories.append(H)
            for a in range(U + 1):
                P = prices(shp, a, U)
                for q in (P[0], None):
                    rows = []
                    for mode in ("all", "one", "split", "early"):
                        D = A.direct(shp, P, U, U, q, mode, 2)
                        if mode != "early":
                            cost, L = A.choices(shp, P, U, U, q, mode)
                            assert tuple(z - cost for z in D) == solve(L, (0, 0, 0))
                        rows.append(D)
                    L, R, T, E = rows
                    assert L[0] == R[0] == T[0] == E[0]
                    assert L[2] <= E[2] and R[2] <= T[2] <= L[2]
                    key = (
                        int(q is None),
                        len(A.roots),
                        E[1] - L[1],
                        E[2] - L[2],
                        T[2] - R[2],
                    )
                    early[key] += 1
                    examples.setdefault(key, (shp, a, rows))
        contact = [histories[0][j][0][1][-5] for j in (0, 1)]
        assert contact == [104, 103]
        result.append(
            {
                "start": start,
                "tests": n,
                "keys": sorted(A.options),
                "roots": A.roots,
                "shapes": shapes,
                "counts": counts,
                "comparisons": N,
                "histories": histories,
                "early": [[k, c, examples[k]] for k, c in sorted(early.items())],
            }
        )
    return {"unit": U, "cycles": cycles, "result": result}
