"""Planar rows, the first two binary precisions and the price of reading a pair."""

from collections import deque
from itertools import combinations
from math import gcd

from sympy import Matrix

from ..fiftyfive import oddmotion, ulamodd
from ..fiftyfive.ulamrank import diagrams, smith

START = tuple(range(10))


def _matrices():
    sites, columns, _, _ = oddmotion.rows(5)
    X = Matrix(columns)
    S, _ = ulamodd.incidence(5)
    _, pairs, H = ulamodd.orbit_matrix(5, S)
    V = H * ulamodd.basis(5)
    p = [S.index(pairs[i][0]) for i in [0, 1, 3, 7]]
    U = V[p, :].inv() * X[p, :]
    assert list(S) == sites and abs(U.det()) == 1 and V * U == X
    R = ulamodd.readings(S, 5) * X
    I = [diagrams(5).index(next(iter(o))) for o in oddmotion.sectors(5)]
    M = R[I, :]
    assert set(map(tuple, R.tolist())) == {(0,) * 4} | set(
        map(tuple, M.tolist())
    ) | set(map(tuple, (-M).tolist()))
    return sites, columns, U, I, M


def _menu(sites, columns):
    costs = [len(oddmotion.arrange(t)[2]) for t in sites]
    names, menu, chosen = {(0,) * 4: ""}, {}, []
    rows = [tuple(map(int, row)) for row in columns]
    for i in sorted(range(len(sites)), key=costs.__getitem__):
        v = rows[i]
        if v in names:
            continue
        name = chr(65 + len(chosen))
        names[v] = names[tuple(-x for x in v)] = name
        chosen.append(i)
        menu[name] = {"window": list(sites[i]), "row": list(v), "cost": costs[i]}
    oddmotion.replay(sites, columns, chosen)
    return menu, {t: names[v] for t, v in zip(sites, rows)}


def _pairs(M, menu):
    P = M / 6
    result = {}
    for a, b in combinations(menu, 2):
        Q = Matrix([menu[x]["row"] for x in (a, b)])
        factors = smith(M.col_join(Q))
        # Two new and two old rows, with the old rows divided by six.
        g = gcd(
            *(int(Q.col_join(P[[i, j], :]).det()) for i, j in combinations(range(4), 2))
        )
        assert smith(Q) == [1, 1] and factors == [1, 1, 6, 6 * g]
        same = all((Q[0, i] - Q[1, i]) % 2 == 0 for i in (0, 2))
        assert g == 1 + same
        result[a + b] = factors
    return result


def _swap(w, i):
    return w[:i] + (w[i + 1], w[i]) + w[i + 2 :]


def _home(w):
    result = []
    while w != START:
        i = next(i for i in range(9) if w[i] > w[i + 1])
        result.append(i)
        w = _swap(w, i)
    return tuple(result)


def _routes(names, cap):
    """Keep only an order and a first reading. Any second hit closes a pair."""
    open_paths, closed_paths = {}, {}
    hits = {}
    seen = set()
    queue = deque([(START, 0, "", ())])
    while queue:
        w, d, first, path = queue.popleft()
        if (w, first) in seen:
            continue
        seen.add((w, first))
        if w not in hits:
            window = w + w
            choices = {names[tuple(sorted(window[i : i + 5]))] for i in range(5)}
            hits[w] = sorted(choices & set("ABCDEF" if cap == 4 else "EF"))
        # A zero-cost choice of first hit precedes all unit-cost swaps.
        if not first:
            for a in hits[w]:
                queue.appendleft((w, d, a, path))
        else:
            for b in hits[w]:
                if first == b:
                    continue
                key = "".join(sorted((first, b)))
                open_paths.setdefault(key, path)
                if key not in closed_paths or len(path) + d < len(closed_paths[key]):
                    closed_paths[key] = path + _home(w)
        for i in range(9):
            e = d + (1 if w[i] < w[i + 1] else -1)
            if e <= cap and len(path) + 1 + e <= 14:
                v = _swap(w, i)
                if (v, first) not in seen:
                    queue.append((v, e, first, path + (i,)))
    assert open_paths.keys() == closed_paths.keys()
    assert len(open_paths) == (15 if cap == 4 else 1)
    assert max(map(len, open_paths.values())) + cap <= 14
    return {
        k: {"open": list(open_paths[k]), "closed": list(closed_paths[k])}
        for k in sorted(open_paths)
    }


def run():
    sites, columns, U, indices, M = _matrices()
    menu, names = _menu(sites, columns)
    assert len(menu) == 8
    for v in menu.values():
        assert smith(M.col_join(Matrix([v["row"]]))) == [1, 6, 6, 12]
    pairs = _pairs(M, menu)
    routes = {str(cap): _routes(names, cap) for cap in range(4, 8)}
    return {
        "coordinates_to_ulamodd": [[int(x) for x in row] for row in U.tolist()],
        "diagram_indices": indices,
        "planar": [[int(x) for x in row] for row in M.tolist()],
        "smith": smith(M),
        "menu": menu,
        "pairs": pairs,
        "routes": routes,
    }
