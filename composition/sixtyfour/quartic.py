"""LXIV. Costs of full fields, genuine integral plane charges and common returns."""

from functools import cache
from itertools import combinations, permutations, product

from ..sixtytwo.quartic import words
from ._write import emit

REAL = [
    "01202",
    "01322",
    "01402",
    "02620",
    "02702",
    "03402",
    "03722",
    "04502",
    "05620",
    "05700",
    "06700",
    "12320",
    "12700",
    "13522",
    "14602",
    "14722",
    "15600",
    "16702",
    "23400",
    "23622",
    "24522",
    "24700",
    "25620",
    "25720",
    "34620",
    "35720",
    "36700",
    "45600",
]

GAUSSIAN = [
    "01210",
    "01320",
    "01433",
    "01533",
    "01610",
    "01730",
    "02333",
    "02403",
    "02521",
    "02602",
    "02700",
    "03400",
    "03531",
    "03630",
    "03713",
    "04531",
    "04621",
    "04713",
    "05620",
    "05730",
    "06712",
    "12302",
    "12431",
    "12522",
    "12633",
    "12703",
    "13413",
    "13531",
    "13622",
    "13703",
    "14501",
    "14632",
    "14730",
    "15630",
    "15723",
    "16711",
    "23410",
    "23511",
    "23632",
    "23723",
    "24520",
    "24631",
    "24713",
    "25603",
    "25721",
    "26733",
    "34523",
    "34620",
    "34723",
    "35601",
    "35711",
    "36702",
    "45600",
    "45700",
    "46730",
    "56721",
]

FIXED = [(0, 1, t) for t in (0, 1, 2)] + [
    (i, j, 0) for i, j in [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (2, 3)]
]


@cache
def sector(j):
    return {w: k for k, w in enumerate(w for w in words() if w.count(1) == j)}


def triple_rows(menu, degree):
    index = sector(degree)
    for code in menu:
        i, j, k, p, q = map(int, code)
        for w in index:
            if (w[i], w[j], w[k]) != (-1, 0, 1):
                continue
            row = 0
            for a, b, c in permutations((-1, 0, 1)):
                sign = (a - b) * (b - c) * (c - a) // 2
                v = list(w)
                v[i], v[j], v[k] = a, b, c
                entry = sign * pow(2, (p * b + q * c) % 4, 5) % 5
                row += entry << (4 * index[tuple(v)])
            yield row


def rank_five(rows, width):
    # Four bits for each field element. A sum of residues is at most 8.
    units = ((1 << (4 * width)) - 1) // 15
    three, eight = 3 * units, 8 * units

    def add(x, y):
        total = x + y
        flags = ((total + three) & eight) >> 3
        return total - 5 * flags

    pivots = {}
    for x in rows:
        while x:
            k = (x.bit_length() - 1) // 4 * 4
            if k not in pivots:
                inv = pow(x >> k, -1, 5)
                twice = add(x, x)
                scales = [0, x, twice, add(twice, x), add(twice, twice)]
                pivots[k] = [scales[(-inv * j) % 5] for j in range(5)]
                break
            x = add(x, pivots[k][x >> k])
        if len(pivots) == width:
            break
    return len(pivots)


def finite(menu):
    return [rank_five(triple_rows(menu, j), len(sector(j))) for j in (1, 2, 3)]


def matchings(points):
    if not points:
        yield ()
        return
    a = points[0]
    for j, b in enumerate(points[1:], 1):
        for tail in matchings(points[1:j] + points[j + 1 :]):
            yield ((a, b), *tail)


@cache
def pham_bits():
    shifts = [(0, *w) for w in product(range(3), repeat=7)]
    masks = {}
    for i, j in combinations(range(8), 2):
        for k in range(4):
            # x_i=zeta*i^k x_j iff x_j=zeta*i^(-k-1)x_i.
            plus = sum(
                1 << l for l, w in enumerate(shifts) if (k + 1 + w[j] - w[i]) % 4 == 0
            )
            minus = sum(
                1 << l for l, w in enumerate(shifts) if (k + w[j] - w[i]) % 4 == 0
            )
            masks[i, j, k] = plus, minus
    return masks


def pham_planes(edge):
    """Signed up to the overall orientation of a column, packed modulo four."""
    masks = pham_bits()
    idx = tuple(j for j in range(8) if j not in edge[:2])
    for match in matchings(idx):
        for t in product(range(3), repeat=len(match)):
            x, y = masks[edge]
            for (i, j), k in zip(match, t, strict=True):
                a, b = masks[i, j, k]
                x, y = (x & a) | (y & b), (x & b) | (y & a)
            yield x | y, y


def extend(basis, halves, edges):
    for e in edges:
        for lo, hi in pham_planes(e):
            while lo:
                k = lo.bit_length() - 1
                if k not in basis:
                    basis[k] = (lo, hi)
                    break
                a, b = basis[k]
                hi ^= b ^ (lo & a)
                lo ^= a
            else:
                halves.append(hi)


def two_ranks(basis, halves):
    low = {k: v[0] for k, v in basis.items()}
    for row in halves:
        while row:
            k = row.bit_length() - 1
            if k not in low:
                low[k] = row
                break
            row ^= low[k]
        if len(low) == 1107:
            break
    return len(basis), len(low)


def betti():
    common = {}
    halves = []
    extend(common, halves, FIXED)
    ranks = {}
    for q in ([0], [1], [2], [3], [0, 1], [1, 2], [1, 3], [2, 3]):
        d, h = common.copy(), halves.copy()
        extend(d, h, [(1, 4, t) for t in q])
        ranks["".join(map(str, q))] = two_ranks(d, h)
    return ranks


def gluing():
    def first(x):
        a, b, c = x
        return a + 2 * b - c, b, c

    def second(x, sign=1):
        a, b, c = x
        return a, b - sign * (2 * a + c), c

    def third(x):
        a, b, c = x
        return a, b, c + 4 * (a + b)

    def trip(x):
        return second(first(third(x)))

    v = (1, 0, 0)
    r = (-1, 1, 2)
    assert trip(r) == r
    turns = [trip(v), second(trip(second(v)), -1)]
    assert turns == [(-3, 2, 4), (1, -2, -4)]
    counts = []
    for n in (2, 3, 4):
        returns = {tuple(s - x[-1] for s in x[:-1]) for x in product((-2, 2), repeat=n)}
        counts.append([n, (n - 1) * (n - 2) // 2, 729 * n - 183, len(returns), 2**n])
    return {"returns": turns, "counts": counts}


def run():
    return {
        "real": finite(REAL),
        "gaussian": finite(GAUSSIAN),
        "betti": betti(),
        "gluing": gluing(),
    }


if __name__ == "__main__":
    emit(run)
