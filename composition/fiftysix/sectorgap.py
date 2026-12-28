"""Private cells in sectors and ten public half-price templates."""

from collections import Counter
from itertools import product


def largest_sum(bills, money, split):
    """Two private sectors, paying for their outside contacts separately."""
    best = [0] * (money + 1)
    if split:
        for a in sorted({x for x, y in bills}):
            for j, b in enumerate(sorted(y for x, y in bills if x <= a), 1):
                if a + b > money:
                    break
                best[a + b] = max(best[a + b], j)
    else:
        for j, bill in enumerate(sorted(x + y for x, y in bills), 1):
            if bill <= money:
                best[bill] = j
    for i in range(1, money + 1):
        best[i] = max(best[i - 1], best[i])
    return max(a + b for a, b in zip(best, reversed(best), strict=True))


def radii(n):
    # L² triangles per sector in H_{n-3}. For each trigger in a
    # sector, upper bound the private mass if its menu owns j sectors.
    L = n - 3
    full = 3 * (L + 2) ** 2
    possible = [0] * min(6, full // L**2)
    pair, flank = [], []
    for r in range(L):
        D = L - r
        for t in range(r + 1):
            each = 1 + int(t < r)
            single = 2 * L * L + 4 * L * D - 2 * t * (r - t)
            if single <= full:
                possible[0] += each
            near = 2 * L * D - D**2 + t**2
            far = D**2 + 2 * t * D
            if 2 * L * L + 4 * L * D + t**2 <= full:
                pair.extend([(near, far)] * each)
            triple = 3 * L * L + 2 * L * D + D**2
            if triple <= full:
                possible[2] += each
            if triple + t**2 <= full:
                flank.extend([(near, 0)] * each)
    possible[1] = largest_sum(pair, full - 2 * L**2, split=n <= 22)
    possible[2] += largest_sum(flank, full - 3 * L**2 - 1, split=False)
    for j in range(3, len(possible)):
        possible[j] = (j + 1) * L**2
    modes = sorted(
        (sum(possible[i - 1] for i in mode if i), mode)
        for mode in product(range(len(possible) + 1), repeat=3)
        if sum(mode) <= 6 and list(mode) == sorted(mode)
    )
    need = 6 * L**2 - full
    return n, need, possible, modes[-1]


def templates():
    # Coordinates are three cyclic differences. Endpoints in eighths.
    half = (0, 4)
    part = (0, 3)
    mid = (3, 5)
    high = (4, 8)
    result = [
        (half, half, (0, 6)),
        (half, half, (6, 8)),
        (half, high, part),
        (half, high, mid),
        (half, high, (5, 8)),
    ]
    return result + [tuple((8 - b, 8 - a) for a, b in row) for row in result]


def area(row):
    # Area of the summed plane section in eighths, doubled.
    s = sum(b for a, b in row)
    side = [8 + b - a for a, b in row]
    return sum(
        (-1) ** sum(bits)
        * max(0, s - sum(x * b for x, b in zip(side, bits, strict=True))) ** 2
        for bits in product(range(2), repeat=3)
    )


def volumes(u):
    """Count guaranteed triangle contacts with anchor u on a grid."""
    L, r, t = u
    D = L - r
    return (
        L**2,
        (L - t) ** 2 + 2 * t * D,
        (L - (r - t)) ** 2 + 2 * (r - t) * D,
        D**2 + 2 * t * D,
        D**2 + 2 * (r - t) * D,
        D**2,
    )


def run(times, inputs):
    Q = templates()
    A = [area(q) for q in Q]
    assert len(Q) == 10 and max(A) <= 192
    blocks = Counter(
        sum(all(a <= p < b for (a, b), p in zip(q, z, strict=True)) for q in Q)
        for z in product(range(8), repeat=3)
    )
    assert blocks == {1: 512}
    R = [radii(n) for n in range(5, 54)]
    moments = [n for n, need, H, (cap, _) in R if cap >= need]
    assert moments[-1] < 53
    return {"areas": A, "templates": Q, "private": R, "threshold": moments[-1] + 1}
