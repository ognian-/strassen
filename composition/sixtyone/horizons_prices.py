"""Distance at the menu deadline with two independent chart bits."""

from itertools import combinations

from .horizons import emit


def paley(p):
    sq = {i * i % p for i in range(1, p)}
    H = [[0] * p] + [[int((j - i) % p not in sq) for j in range(p)] for i in range(p)]
    return H


def bound(m, d):
    w = m * m // 4
    x = m * (m - 1) * d // 2 + (d & 1) * m * (m - 2) // 4
    return max(4 + (d == 2), (x + w - 1) // w)


def seed(m, d):
    forms = list(range(1, 16))
    log = [[(i & v).bit_count() % 2 for v in forms] for i in range(m)]
    if d <= 2:
        keep = [1, 2, 4, 8] + ([15] if d == 2 else [])
    elif d <= 4:
        keep = list(range(8 + (4 - d), 16))
    elif d in (5, 6) and m == 12:
        return [v[: d + 5] for v in paley(11)]
    elif d <= 8:
        keep = forms[9 - d if d < 7 else 8 - d :]
    else:
        return [v[: d + 9] for v in paley(19)[:m]]
    return [[v[k - 1] for k in keep] for v in log]


def code(m, d):
    m0 = 6 if m == 12 else 8
    q = max(0, (d - 3) // m0)
    a = seed(m, d - q * m0)
    b = seed(m, m0)
    rows = [u + v * q for u, v in zip(a, b, strict=True)]
    assert len(rows[0]) == bound(m, d)
    assert (
        min(
            sum(x != y for x, y in zip(u, v, strict=True))
            for u, v in combinations(rows, 2)
        )
        >= d
    )
    return [int("".join(map(str, row)), 2) for row in rows]


def run():
    data = []
    for m in (12, 16):
        period = 6 if m == 12 else 8
        data.append(
            {
                "m": m,
                "residues": [
                    [d, bound(m, d), code(m, d)] for d in range(1, period + 3)
                ],
                "bills": [bound(m, d) for d in range(1, 3 * period + 1) if code(m, d)],
            }
        )
    tariffs = []
    for n, cap, m in ((18, 75, 12), (21, 108, 16), (21, 109, 16), (21, 110, 12)):
        v = bound(m, 6)
        tariffs.append(
            [
                n,
                cap,
                m,
                v,
                [[old + v, old + v * cnt] for old, cnt in ((-17, 482), (-8, 56))],
            ]
        )
    return {"periods": data, "tariffs": tariffs}


if __name__ == "__main__":
    emit(run)
