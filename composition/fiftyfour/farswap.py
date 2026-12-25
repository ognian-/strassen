"""Two dates with identical bills and unbounded nearest named interchange distance."""

from itertools import permutations

from ..fortyseven.common import get
from ._equal import Library, relations, sizes, swaps


def pair(m):
    # Rows are zero based, the two opposite service dates start at one.
    w = (0, 0, 2, 1) + (0, 1, 2) * (m - 2) + (1,)
    I = [i for i, v in enumerate(w) if v == 0 and i != 1]
    J = [i for i, v in enumerate(w) if v == 2]
    u = list(w)
    path = [w]
    for i, j in zip(I, J, strict=True):
        u[i], u[j] = u[j], u[i]
        path.append(tuple(u))
    assert u[:4] == [2, 0, 0, 1] and u[1] == w[1]
    assert all(sizes(v) == (m, m, m - 1) for v in path)
    for t in path:
        i = 1 if t != w else 0
        assert t[i] == t[i + 1] and t[i] in t[i + 2 :]
    assert (relations(w) ^ relations(u)).bit_count() == 2 * (m - 1)
    return path


def lanes(lib):
    # An upper bound for purchasing on a label in r batches. Shift
    # every batch to the first r arrivals. All nested gains are strict.
    for T, a in lib.rates.items():
        for j in lib.pool:
            S = tuple(sorted((*T, j)))
            if S in lib.rates:
                assert lib.rates[S] > a
    log = []
    for widths, n in [
        ((1,), 3),
        ((2,), 3),
        ((2, 1), 3),
        ((1, 2), 3),
        ((2, 1, 1), 4),
        ((1, 2, 1), 4),
        ((1, 1, 2), 4),
    ]:
        rows = []
        for t in permutations(lib.pool, sum(widths)):
            h = ()
            total = 0
            j = 0
            for b in widths:
                now = t[j : j + b]
                j += b
                total += lib.rates[h] - sum(16 + (q.bit_count() + 1) // 2 for q in now)
                h = tuple(sorted((*h, *now)))
            v = lib.rates[h]
            rows.append((total + v * (n - len(widths)), v, t))
        top = max(rows)
        assert top[1] == max(q[1] for q in rows)
        log.append([widths, n, len(rows), top])
    return log


def run(times, inputs):
    S = get("shelves", inputs)
    lib = Library(S)
    proof = lanes(lib)
    tests = []
    for m in range(3, 14):
        path = pair(m)
        for t, w in enumerate((path[0], path[-1])):
            Z = lib.evaluate(w, proof=True)
            a = 1236 + (m - 3) * 959
            b = a + 402 if m == 3 else 3485 + (m - 4) * 2272
            assert Z[0] == [(len(w) * lib.base - u, (1 + t,)) for u in (a, b)]
            tests.append([m, t, w, *Z])
    other = []
    for a, b, w in [(0, 0, (0, 0, 0, 0, 1, 1, 2, 2)), (3, 0, (0, 0, 0, 0, 1, 1, 1, 1))]:
        E = next(r for r in get("shortshelf", inputs) if r[:3] == [a, b, 14335])
        I = E[4]["witness"][-1]
        assert I[0] == 3 and tuple(I[4]) == w
        costs = [
            (q, lib.evaluate(q, (b, 14335), True))
            for q in [w] + [tuple(u) for i, j, u in I[-1]]
        ]
        old = set(costs[0][1][0][1][1])
        direct = sorted([u, v, lib.evaluate(t, (b, 14335))[1]] for u, v, t in swaps(w))
        if a == 0:
            assert all(old & set(t[1]) for u, v, t in direct)
        assert not old & set(costs[-1][1][0][1][1])
        other.append([a, costs, direct])
    return {"slopes": proof, "switch": tests, "catalogues": other}
