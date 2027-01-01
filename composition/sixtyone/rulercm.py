"""Two named motions and a damaged reading in the integral CM lift comparison."""

from collections import Counter
from itertools import permutations, product

from .calibrations import save

TAGS = (0, 14, 13, 15, 4, 8, 12, 12)
A, B, C, D = (
    sum(((m >> i) & 1) << j for j, m in enumerate(TAGS)) for i in reversed(range(4))
)
E = tuple(s for s in range(256) if not s.bit_count() % 2)
GROUP = tuple(product(range(4), repeat=3))


def bit(m, i):
    return (m >> i) & 1


def form(x, y):
    return (x & y).bit_count() % 2


def span(generators):
    X = {0}
    for v in generators:
        X.update([x ^ v for x in X])
    return X


def sign(m):
    return (-1) ** ((m.bit_count() // 2) + (m >> 4).bit_count())


def factor(m):
    return int(not form(A, m) and not form(B, m)) - (-1) ** form(A ^ B, m) * int(
        not form(C, m) and not form(D, m)
    )


def bases():
    H = [s for s in E if all(not form(s, v) for v in (A, B, C, D))]
    assert len(H) == 8
    a = H[1]
    b = next(s for s in H if s not in span([255, a]))
    assert span([255, a, b]) == set(H)
    T0 = [s for s in E if not (form(s, C) or form(s, D))]
    g, h = (
        next(s for s in T0 if (form(s, A), form(s, B)) == y) for y in ((1, 0), (0, 1))
    )
    return (a, b), (1, 1 ^ g, 1 ^ h)


def lift(s):
    v = [bit(s, i) for i in range(8)]
    v[0] += (1 - sum(v[:4]) + sum(v[4:])) % 4
    assert max(v) < 4
    return v


def pairings(moves, base):
    H = span([255, *moves])
    T = span([255, *moves, *base])
    assert len(T) == 8 * len(H)
    histogram = Counter()
    for p in permutations(range(4, 8)):

        def count(U, p=p):
            return len(
                {
                    sum(form(x, (1 << i) + (1 << j)) << i for i, j in enumerate(p))
                    for x in U
                }
            )

        histogram[(count(T) // count(H)).bit_length() - 1] += 1
    return [
        len(H),
        len(T),
        [histogram[i] for i in (1, 2, 3)],
        16 << (6 - max(histogram)),
    ]


def divisors(W):
    """Terms (coefficient, contrast pairs, dot pairs) in increasing site order."""
    current = W.copy()
    terms = []
    while any(current):
        level = min(x.bit_count() for x, w in enumerate(current) if w)
        x = max(i for i, w in enumerate(current) if w and i.bit_count() == level)
        c = current[x]
        S = {i for i in range(8) if not bit(x, i)}
        contrasts = []
        for j in range(8):
            if bit(x, j):
                i = max(u for u in S if u < j)
                S.remove(i)
                contrasts.append((i, j))
        sites = sorted(S)
        dots = list(zip(sites[::2], sites[1::2], strict=True))
        terms.append([c, contrasts, dots])
        value = {0: c}
        for i, j in contrasts:
            value = {
                x + t: y * e
                for t, e in ((1 << i, -1), (1 << j, 1))
                for x, y in value.items()
            }
        for i, j in dots:
            value = {
                x + t: y for t in (0, (1 << i) + (1 << j)) for x, y in value.items()
            }
        for m, v in value.items():
            current[m] -= v
    return terms


def transported(W, L, g):
    v = [sum(x * row[j] for x, row in zip(g, L, strict=True)) % 4 for j in range(8)]
    mask = sum((u % 2) << j for j, u in enumerate(v))
    base = (-1) ** sum((u + 1) // 2 for u in v)
    return [base * (-1) ** form(x ^ mask, mask) * W[x ^ mask] for x in range(256)]


def check(L, W):
    U = [sign(m) if m in E else 0 for m in range(256)]
    V = [0 if m in E else -sign(m) for m in range(256)]
    rows = {}
    cols = {}
    totals = [[0] * 256 for _ in range(2)]
    for g in GROUP:
        a, b = ((16, 0), (0, 16), (-16, 0), (0, -16))[sum(g) % 4]
        Z = transported(W, L[0], g)
        assert all(Z == transported(W, l, g) for l in L[1:])
        for i, z in enumerate(Z):
            totals[0][i] += a * z
            totals[1][i] += b * z
        cols[g] = Z
        rows[g] = [a, b]
    assert totals == [[128 * w for w in X] for X in (U, V)]
    for g in GROUP:
        h = ((g[0] + 2) % 4, *g[1:])
        assert rows[h] == [-v for v in rows[g]]
        assert cols[h] == [-v for v in cols[g]]
    return Counter(tuple(v) for v in rows.values())


def program():
    moves, base = bases()
    L = [
        [lift(m), lift(base[1]), lift(base[2])]
        for m in (base[0], base[0] ^ moves[0], base[0] ^ moves[1])
    ]
    W = [0] * 256
    for m in E:
        W[m] = sign(m) * factor(m)
        assert (
            sum(
                factor(m ^ x)
                for x in (0, base[0] ^ base[1], base[0] ^ base[2], base[1] ^ base[2])
            )
            == 1
        )
    for m in range(256):
        if m not in E:
            assert sum((-1) ** bit(m, i) * W[m ^ (1 << i)] for i in range(8)) == 0
    roles = check(L, W)
    return {
        "moves": moves,
        "base": base,
        "lifts": L,
        "prices": [pairings(moves[:i], base) for i in range(3)],
        "divisors": divisors(W),
        "terms": [[m, w] for m, w in enumerate(W) if w],
        "outputs": [[*p, n] for p, n in sorted(roles.items())],
    }


if __name__ == "__main__":
    save(program())
