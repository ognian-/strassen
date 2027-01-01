"""LXIII. Changing signs on all thirty used addresses of the two pentagons."""

from collections import Counter
from functools import cache
from itertools import permutations, product

from ..fiftynine.pentagon import H, R, S, legs, pairs
from ._write import emit

SIGNS = tuple(product((1, -1), repeat=2))
FIVE = tuple(product((1, -1), repeat=5))


def reps():
    return [(0, *p) for p in permutations(range(1, 5)) if p[0] < p[-1]]


def side(w):
    U, V = legs(w)
    return [
        [(v, tuple((U[i][v] * V[k][v]).pair())) for j, v in enumerate(ij)]
        for i, k, ij in [(i, i, h) for i, h in enumerate(pairs(w))]
        + [(i, k, w) for i, k in product((5, 6), repeat=2)]
    ]


def plus(z, w):
    a, b = z
    c, d = w
    return (a * c + b * d, a * d + b * c + b * d)


@cache
def bill(x, y, goal):
    return tuple((a, b) for a, b in product(SIGNS, repeat=2) if test(x, y, a, b, goal))


def test(x, y, a, b, goal):
    c = d = 0
    for (u, z), p in zip(x, a, strict=True):
        for (v, w), q in zip(y, b, strict=True):
            i, j = plus(z, w)
            c += p * q * H(u, v) * i
            d += p * q * H(u, v) * j
    return (c, d) == (goal, 0)


def solve(X, Y):
    valid = [[bill(x, y, 5) for y in Y[:5]] for x in X[:5]]
    for s in SIGNS[:2]:
        allow = [[b for a, b in h if a == s] for h in valid[0]]
        for v in product(*allow):
            choices = [
                [
                    a
                    for a in SIGNS
                    if all((a, b) in h for h, b in zip(line, v, strict=True))
                ]
                for line in valid[1:]
            ]
            for u in product(*choices):
                yield (s, *u), v


@cache
def extra(X, Y, v):
    return [
        s
        for s in FIVE
        if all(
            test(x, y, s, t, 5 if i in (0, 3) else 0)
            for i, x in enumerate(X)
            for y, t in zip(Y, v, strict=True)
        )
    ]


def variants(w, orders=None):
    coeff = side(w)
    for p in orders or reps():
        order = tuple(w[i] for i in p)
        yield tuple(
            tuple((i, c) for i, (_, c) in zip(t, D, strict=True))
            for t, D in zip(
                [*pairs(order), order, order, order, order], coeff, strict=True
            )
        )


def orbit(w, v):
    orders = [
        tuple((k + 2 * z * i) % 5 for i in range(5))
        for k, z in product(range(5), (1, -1))
    ]
    Y = next(variants(v, orders))
    out = []
    for X in variants(w, orders):
        masks = set()
        for r in FIVE:
            ok = tuple(i for i, b in enumerate(Y[:5]) if test(X[5], b, r, (1, -1), 5))
            masks.add(ok)
        out.append(sorted(masks))
    return out


def run():
    keep = []
    hist = Counter()
    diagonals = []
    for (i, X), (j, Y) in product(enumerate(variants(R)), enumerate(variants(S))):
        num = [0] * 3
        for u, v in solve(X, Y):
            num[0] += 1
            L = extra(X[5:], Y[:5], v)
            T = extra(Y[5:], X[:5], u)
            num[1] += len(L) * len(T)
            masks = []
            for P, Q, w in ((X, Y, v), (Y, X, u)):
                words = [
                    [
                        k
                        for k, (b, d) in enumerate(zip(Q, w, strict=False))
                        if test(a, b, r, d, 5)
                    ]
                    for r in FIVE
                    for a in P[5:6]
                ]
                masks.append(words)
            diagonals.append([i, j, u, v, masks])
            for s, t in product(L, T):
                if all(
                    test(x, y, s, t, 5 if a in (0, 3) and b in (0, 3) else 0)
                    for a, x in enumerate(X[5:])
                    for b, y in enumerate(Y[5:])
                ):
                    keep.append([i, j, u, v, s, t])
                    num[2] += 1
        hist[tuple(num)] += 1
    return {
        "orders": reps(),
        "hist": sorted(hist.items()),
        "wins": keep,
        "stars": [orbit(R, S), orbit(S, R)],
        "diagonal": diagonals,
    }


if __name__ == "__main__":
    emit(run)
