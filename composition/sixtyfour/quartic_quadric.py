"""LXIV. Marked quadratic readings on the fixed Fermat sixfold."""

from functools import cache
from itertools import combinations, product
from math import comb, prod

from ..sixtytwo.quartic import modular_rank, triples, words
from ._write import emit
from .quartic import FIXED
from .quartic_loss import invisible, rotate

CODES = [
    (-1, -4, 1, 4, 1, -4, 1, -4),
    (-1, -1, -1, 1, -4, -4, 4, 4),
    (-1, -1, -4, -4, 4, -4, -1, -1),
    (1, -4, -4, -1, 4, -1, 1, -4),
    (-1, -4, -4, -1, 1, -4, 4, 1),
    (1, 4, 1, -4, 4, -4, 1, -1),
    (-1, -1, 4, 4, 1, 4, 1, 4),
    (4, -4, -1, -4, -4, -1, -1, -1),
    (4, 1, 4, 1, 4, -4, 1, -1),
    (4, 4, 4, -1, 1, -4, 1, 1),
    (-4, 1, 4, -1, 1, 4, 1, 4),
    (1, 4, -1, 1, -4, -4, 4, -1),
]


def extreme():
    rows = []
    for n in range(3, 9):
        counts = []
        outside = sum(sum(w) == 0 for w in product(range(-1, 2), repeat=8 - n))
        for p in range(n + 1):
            counts.append(
                outside
                * sum(
                    comb(p, a)
                    * comb(n - p, b)
                    * comb(a + b, (a + b) // 2)
                    // ((a + b) // 2 + 1)
                    for a, b in product(range(p + 1), range(n - p + 1))
                    if a - b == 2 * (2 * p - n)
                )
            )
        rows.append(counts)
    return rows


@cache
def noncrossing(T):
    if not T:
        return [()]
    result = []
    for k in range(1, len(T), 2):
        for a in noncrossing(T[1:k]):
            for b in noncrossing(T[k + 1 :]):
                result.append(((T[0], T[k]), *a, *b))
    return result


def diagonal_rows(T, c):
    if sum(abs(c[k]) == 4 for k in T) * 2 != len(T):
        return
    ind = {A: i for i, A in enumerate(combinations(T, len(T) // 2))}
    for m in noncrossing(T):
        row = []
        for signs in product(range(2), repeat=len(m)):
            picked = tuple(sorted(e[j] for e, j in zip(m, signs, strict=True)))
            row.append((ind[picked], (-1) ** sum(signs) * prod(c[h] for h in picked)))
        yield row


def diagonal():
    counts = []
    assert all(c.count(4) + c.count(-4) == 4 for c in CODES)
    for k in range(0, 9, 2):
        scores = []
        for T in combinations(range(8), k):
            score = modular_rank(row for c in CODES for row in diagonal_rows(T, c))
            assert score == comb(k, k // 2)
            scores.append(score)
        counts.append([len(scores), min(scores), sum(scores)])
    assert sum(v[2] for v in counts) == 1107
    return counts


def binary(edge):
    i, j, t = edge
    a = pow(2, 2 * t + 1, 17)
    for h, k, m in triples(i, j):
        yield ((h, 1), (k, a), (m, a * a % 17))


def lines(t):
    i, j, k, l, phase = t
    for p, q in ((k, l), (l, k)):
        for m in range(4):
            yield (i, p, m), (j, q, (phase - 1 - m) % 4)


def line_rows(key):
    (a, b, m), (c, d, n) = key
    r = pow(2, 2 * m + 1, 17)
    s = pow(2, 2 * n + 1, 17)
    rest = [j for j in range(8) if j not in {a, b, c, d}]
    for w in product(range(-1, 2), repeat=4):
        if sum(w):
            continue
        v = [0] * 8
        for i, t in zip(rest, w, strict=True):
            v[i] = t
        row = []
        for i, j in product(range(3), repeat=2):
            v[a], v[b], v[c], v[d] = 1 - i, i - 1, 1 - j, j - 1
            row.append((words()[tuple(v)], r**i * s**j % 17))
        yield row


def mixed(menu, section):
    ordinary = [row for e in menu for row in binary(e)]
    extra = [row for pair in lines(section) for row in line_rows(pair)]
    return [modular_rank(ordinary), modular_rank(extra), modular_rank(ordinary + extra)]


HOLES = [
    [(362, 1, 0), (95, 1, 0), (20, 1, 0), (6, -1, 0), (2, -1, 0), (1, -1, 0)],
    [(388, 1, 0), (121, 1, 0), (46, -1, 0), (20, 0, -1), (16, -1, 0), (15, -1, 0)],
    [(1091, 1, 0), (1090, 1, 0), (1086, -1, 0), (1060, 1, 0), (985, 0, 1), (718, 0, 1)],
    [(1105, 1, 0), (1104, 1, 0), (1100, 1, 0), (1086, 0, 1), (1011, 0, 1), (744, 0, 1)],
]


def verify(base):
    for entries in HOLES:
        v = {k: (x, y) for k, x, y in entries}
        assert v[entries[0][0]] == (1, 0) and max(v) == entries[0][0]
        assert all(invisible(v, e) for e in base)
        for pair in lines((0, 1, 2, 3, 0)):
            (_, _, a), (_, _, b) = pair
            phases = [
                x + y for x in [0, a + 1, 2 * a + 1] for y in [0, b + 1, 2 * b + 1]
            ]
            for row in line_rows(pair):
                data = [
                    rotate(v.get(k, (0, 0)), p)
                    for (k, _), p in zip(row, phases, strict=True)
                ]
                assert sum(x for x, _ in data) == sum(y for _, y in data) == 0
    assert len({r[0][0] for r in HOLES}) == 4
    return True


def limits():
    pos = [(0, 0), (0, 1)]
    neg = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2), (2, 3)]

    def divisible(w, p):
        i, j = p
        return w[i] == 1 if i == j else w[i] >= 0 and w[j] >= 0

    return [
        [
            a,
            b,
            sum(
                not divisible(w, a) and not divisible(tuple(-x for x in w), b)
                for w in words()
            ),
        ]
        for a in pos
        for b in neg
    ]


def run():
    base = [*FIXED, (1, 4, 0)]
    good = mixed(base, (0, 2, 3, 6, 0))
    assert good == [1094, 133, 1107]
    failed = mixed(base, (0, 1, 2, 3, 0))
    assert failed == [1094, 133, 1103] and verify(base)
    return {
        "leading": limits(),
        "one_group": extreme(),
        "diagonal": diagonal(),
        "binomial": good,
        "control_mod17": failed,
    }


if __name__ == "__main__":
    emit(run)
