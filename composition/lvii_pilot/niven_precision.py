"""Literal dyadic precision in the common real order-24 chart, with a hidden transport."""

from itertools import product

from .niven import cyclo, divmod_monic, replay, square
from .niven_repair import sparse

G = (1, 0, -4, 0, 1)
MARKS = (15, 33, 35, 55)
POINTS = (1, 5, 7, 11)


def multiply(a, b):
    v = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            v[i + j] += x * y
    return divmod_monic(v, G)[1]


def read(n, a):
    # Evaluate first in Z[X]/Phi24, then solve for the four power coefficients.
    src = [0] * 24
    for j, c in square(n):
        src[j * a % 24] += c
    row = list(divmod_monic(src, cyclo(24))[1])
    v = [0] * 4
    for h in range(3, -1, -1):
        powrow = [0] * 24
        for j, x in sparse(*[((1, 1), (-1, 1)) for _ in range(h)]):
            powrow[j % 24] += x
        b = divmod_monic(powrow, cyclo(24))[1]
        # At h=3, X^{-3}=X-X^5. At h=2 and h=1 the leading
        # anti-diagonal entries are similarly triangular.
        i = (0, 7, 6, 5)[h]
        assert abs(b[i]) == 1
        v[h] = row[i] // b[i]
        row = [x - v[h] * y for x, y in zip(row, b, strict=True)]
    assert not any(row)
    return tuple(v)


def signal(v, b):
    return tuple(x % (1 << b) for x in v)


def first(v):
    assert len(set(v)) == 2
    return next(b for b in range(1, 40) if len({signal(x, b) for x in v}) > 1)


def cheapest(records, h):
    cost = [100] * 3
    # Compare every point and transport separately. Counts include unused
    # probes at zero precision. One known erasure removes one whole row.
    for enabled in product((False, True), repeat=3):
        bill = sum(b for b, x in zip(h, enabled, strict=True) if x)

        def unique(target, loss=None, enabled=enabled):
            seen = {}
            for (shift, a), w in records.items():
                key = tuple(x for j, x in enumerate(w) if enabled[j] and j != loss)
                if target == "point" and shift:
                    continue
                answer = shift if target == "shift" else a
                if seen.setdefault(key, answer) != answer:
                    return False
            return True

        if unique("point"):
            cost[0] = min(cost[0], bill)
        if unique("shift"):
            cost[1] = min(cost[1], bill)
        if all(unique("point", j) for j in range(3)):
            cost[2] = min(cost[2], bill)
    return cost


def run():
    base = {n: [read(n, a) for a in POINTS] for n in MARKS}
    assert [base[n][0] for n in MARKS] == [
        (4, 0, -1, 0),
        (5, -10, 0, 2),
        (15, 0, -4, 0),
        (17, 36, 0, -12),
    ]
    for i, n in enumerate(MARKS):
        a, b = set(base[n])
        assert multiply(a, b) == (1, 0, 0, 0)
        assert tuple(u + v for u, v in zip(a, b, strict=True)) == (
            (4, 10, 14, 34)[i],
            0,
            0,
            0,
        )
    # This is the action of multiplication by 5 modulo reflection.
    transport = [POINTS.index(min(a * 5 % 24, -a * 5 % 24)) for a in POINTS]
    now = {n: [(1, 0, 0, 0)] * 4 for n in MARKS}
    rows = []
    for k in range(1, 33):
        now = {
            n: [multiply(u, v) for u, v in zip(now[n], base[n], strict=True)]
            for n in MARKS
        }
        h = [first(now[n]) for n in MARKS]
        e = (k & -k).bit_length() - 1
        assert h == ([2, 3, 4, 4] if not e else [e + 3, e + 3, e + 4, e + 4])
        triple = [h[0], h[1], h[3]]

        def panel(b, h=triple, values=now):
            return {
                (s, i): tuple(
                    signal(values[n][transport[i] if s and j == 2 else i], min(b, h[j]))
                    for j, n in enumerate((15, 33, 55))
                )
                for s in (0, 1)
                for i in range(4)
            }

        costs = cheapest(panel(max(h)), triple)
        assert costs == ([5, 9, 9] if not e else [2 * e + 6, 3 * e + 10, 3 * e + 10])
        seen = []
        for b in range(1, max(h) + 1):
            P = panel(b)
            V = [{P[s, i] for i in range(4)} for s in (0, 1)]
            seen.append([len(V[0]), len(V[1]), len(V[0] & V[1])])
        assert seen[-2:] == [[4, 4, 4], [4, 4, 0]]
        rows.append([k, h, costs, seen])
    return {"readings": base, "powers": rows}


if __name__ == "__main__":
    replay("niven_precision", run)
