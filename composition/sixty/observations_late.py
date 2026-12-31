"""Finite two-lock tests on every active last-sale perturbation, quarter units."""

from ..fortyseven.common import past


def offers(D, L, lock, positive):
    v = 2 if lock == 5 else 5
    U = [x for x in range(15) if x != lock]
    H = 0 if positive else 2
    # Request a forces endpoint 4. The other compulsory request is c at lock 5
    # and b at lock 2. At lock 2 both are negative, making a paid poll useless.
    edges = []
    for s in (4, v):
        raw = []
        for x in U:
            for y in U:
                base = D[s][x] + D[x][y]
                raw.append((base + L[0][y][4], base + L[1][y][v]))
            if lock == 5:
                raw.append(
                    (
                        D[s][x] + H + min(D[x][y] + L[0][y][4] for y in U),
                        D[s][x] + 2 + min(D[x][y] + L[1][y][v] for y in U),
                    )
                )
        # Retain this lower envelope only after pricing all intermediate positions.
        keep = []
        for a, b in sorted(set(raw)):
            if not keep or b < keep[-1][1]:
                keep.append((a, b))
        edges.append(keep)
    return edges


def finite(ops, n):
    table = [(0, 0)]
    log = []
    for k in range(1, n + 1):
        pool = []
        for l in range(k + 1):
            X = table[min(l, k - 1)][0]
            Z = table[l - 1][1] if l else -10000
            pool.append(tuple(min(max(X + a, Z + b) for a, b in row) for row in ops))
        table = pool
        log.append(table)
    return log


def ordinary_bound(n, l, P, H):
    V = min(
        (P + 18) * l,
        H * (n - 1) + (38 - H) * l,
        (18 + H) * n + (2 - H) * ((n + 1) // 2),
    )
    W = min(18 + V, (18 + H) * n + (2 - H) * (n // 2))
    return V, W


def run():
    data = past(54, "offers")
    D = [[2 * x for x in row] for row in data["early"]]
    result = []
    for positive in (0, 1):
        H = 0 if positive else 2
        B = 18 + H
        for role, end in [(0, 4), (1, 2), (1, 5)]:
            for at in range(15):
                if at == end:
                    continue
                L = [[[4 * x for x in row] for row in R] for R in data["late"]]
                id_ = (role, at, end)
                lo = {
                    (1, 4, 2): 20 if positive else 22,
                    (1, 4, 5): 20 + B - 24,
                    (0, 2, 4): B,
                }.get(id_, 0)
                for price in (
                    [lo, lo - 1]
                    if id_ in [(1, 4, 5), (0, 2, 4)]
                    else [lo, lo - 1, 36]
                    if id_ == (1, 4, 2)
                    else [0]
                ):
                    L[role][at][end] = price
                    ops1 = offers(D, L, 5, positive)
                    ops2 = offers(D, L, 2, positive)
                    T = finite(ops1, 16)
                    W = finite(ops2, 16)
                    if price >= lo:
                        for k, table in enumerate(T, 1):
                            assert all(
                                v == ordinary_bound(k, l, L[1][4][2], H)
                                for l, v in enumerate(table)
                            ), (positive, id_, price, k, table)
                    else:
                        if id_ == (1, 4, 5):
                            assert W[-1][-1] == (8 * (price + 24),) * 2
                        if id_ == (0, 2, 4):
                            assert T[-1][-1][0] <= 8 * (20 + price)
                    # Direct lower checks, incl the other locked survivor.
                    U = [y for y in range(15) if y != 2]
                    assert min(D[4][y] + L[0][y][4] for y in U if y != 4) >= 20
                    R = min(D[5][y] + L[0][y][4] for y in U)
                    assert L[1][4][5] + R >= min(
                        20 + B, price + 24 if id_ == (1, 4, 5) else 20 + B
                    )
                    result.append(
                        [positive, id_, price, ops1, ops2, R, T[-1], W[-1][-1]]
                    )
    return {"scale": 4, "entries": result}
