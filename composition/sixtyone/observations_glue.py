"""Price a seven-slice that must extend compatibly in another Pappus direction."""

from itertools import combinations, product

from ..sixty.observations_design_pappus import (
    PARENTS,
    PRICE,
    N,
    certificate,
    letters,
    price,
    reconstruct,
    six,
)
from .observations import emit


def proof():
    c = certificate()
    G = c["good"]
    C = min(c["seven"])
    r, d, b, _a, _A, f, F, s = PRICE.values()
    assert s * F**8 > b * f**8
    U = []
    for m in (7, 8):
        for h, R in product(range(m + 1), repeat=2):
            T = m - h - R
            if T < 0 or h + 3 * R < 9 or 2 * h + 3 * T < 9 or (m, h) == (7, 6):
                continue
            tax = 2 * (m - 6) + 2 * (h + 3 * R - 9) + h
            for j in range(h + 1):
                y = min(2 * j, 9)
                x = h - j
                k = max(0, 9 - y - x) if (m, h) == (7, 5) else 0
                assert h <= 7 and 2 * k <= 9 - y
                L = r ** (9 - x) * b**x * d**y * f ** (2 * k) * F ** (9 - y - 2 * k)
                assert L * G ** (m - 7) * 5**tax > C ** (m - 6) * 7**tax
                U.append([m, h, R, j, x, y, k, tax, L])
    floor = (b * d) ** 9
    assert floor * G**2 * 5**33 > C**3 * 7**33 and G * 5**11 > C * 7**11
    # Uniform input prices, strictly above one bit at excess 1/248.
    assert 9 ** (18 * 248) * G**242 * (C * 7) ** 6 > N ** (18 * 248) * 5**6
    return {"bound": 248, "good": G, "aligned": C, "local": U}


def cases():
    L = []
    for p in PARENTS:
        tags = price(p)
        for o in combinations(p, 3):
            y = letters(o)
            T = [q for q in y if len(q) == 2]
            U = [q for q in y if len(q) == 3]
            if len(T) == 1:
                assert len(U) == 2
                if tags[T[0]] == "b":
                    assert PRICE[tags[U[0]]] * PRICE[tags[U[1]]] >= PRICE["f"] ** 2
                if "d" in tags.values():
                    assert tags[T[0]] == "r"
            elif len(T) == 3:
                assert all(tags[t] == "r" for t in T)
            else:
                assert len(T) == 0 and len(U) in (1, 3)
            assert all(tags[u] != "d" or len(T) == 1 for u in U)
            L.append((len(T), len(U)))
    return [[v, L.count(v)] for v in sorted(set(L))]


def pair():
    L = [letters(o) for o in six()]
    T = [[letters(o) for p, o, x, w in plan] for plan in reconstruct()["seven"]]
    # One physical seven-cover times an actual six-partition.
    rows = []
    for W in T:
        points = [q for t in L for q in t]
        box = list(product(W, L))
        depths = [
            [sum(q in b[j] for b in box) for q in sorted(points)] for j in range(2)
        ]
        assert all(
            any(i in a and j in b for a, b in box) for i, j in product(points, repeat=2)
        )
        good = depths[1].count(7)
        other = sum(n - 6 for n in depths[0])
        assert good == other == 18
        rows.append([len(box), depths])
    return rows


def run():
    return {"proof": proof(), "letters": cases(), "mixed": pair()}


if __name__ == "__main__":
    emit(run)
