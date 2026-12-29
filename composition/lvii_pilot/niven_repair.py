"""Follow-up to the registered observer checks. Only exact integer arithmetic."""

from itertools import combinations, combinations_with_replacement
from math import gcd

from .niven import (
    cyclo,
    divisors,
    divmod_monic,
    mirror,
    primitive,
    replay,
    signed,
    square,
    stab,
    units,
)


def sparse(*polys):
    result = {0: 1}
    for terms in polys:
        new = {}
        for i, x in result.items():
            for j, y in terms:
                new[i + j] = new.get(i + j, 0) + x * y
        result = {k: v for k, v in new.items() if v}
    return tuple(sorted(result.items()))


def chord(i):
    return ((-i, -1), (0, 2), (i, -1))


def fraction(m, s, t):
    # Each entry of the fraction has strictly positive value at primitive points.
    return (sparse(chord(s * t % m), chord(1)), sparse(chord(s), chord(t)))


def move(a, x):
    return [(a * j, v) for j, v in x]


def agrees(m, l, r, a=1):
    return primitive(m, sparse(l[0], move(a, r[1]))) == primitive(
        m, sparse(l[1], move(a, r[0]))
    )


def types(m):
    # Every supplied prime is either a unit or itself a prime divisor of m.
    U = {mirror(m, j) for j in units(m)}
    D = {j for j in divisors(m)[1:-1] if len(divisors(j)) == 2}
    assert not U & D
    possible = {}
    lost = []
    for p, q in combinations_with_replacement(sorted(U | D), 2):
        if (p == q and p in D) or (p * q) % m == 0:
            continue
        S = signed(m, p, q)
        V = fraction(m, p, q)
        assert bool(S) == (primitive(m, V[0]) != primitive(m, V[1]))
        possible[p, q] = S, V
        if S:
            fixes = [a for a in units(m) if 1 < a < m // 2 + 1 and agrees(m, V, V, a)]
            if fixes:
                lost.append([p, q, fixes])
    extra = []
    for p, q in combinations(possible, 2):
        A, x = possible[p]
        B, y = possible[q]
        if agrees(m, x, y):
            if A != B:
                extra.append([p, q])
        else:
            assert A != B
    return [m, len(possible), lost, extra]


def centered(n):
    v = cyclo(n)
    assert len(v) % 2
    return tuple((i - len(v) // 2, x) for i, x in enumerate(v) if x)


def minus(x, y):
    a = dict(x)
    for i, c in y:
        a[i] = a.get(i, 0) - c
    return tuple(sorted((i, x) for i, x in a.items() if x))


def times():
    P, Q = centered(21), centered(22)
    D = minus(P, Q)
    assert D == sparse(((-1, 1), (0, -2), (1, 1)), ((-5, 1), (0, -1), (5, 1)))
    assert primitive(30, D) == (0,) * 30
    assert primitive(30, P) == primitive(30, Q)
    assert len(stab(primitive(30, square(21)))) == 2
    dP, dQ = [(tuple((j, j * x) for j, x in w)) for w in (P, Q)]
    assert primitive(30, sparse(dP, dP)) != primitive(30, sparse(dQ, dQ))
    assert [
        i for i in range(1, 23) if primitive(i, square(21)) == primitive(i, square(22))
    ] == [1, 4, 6]
    assert primitive(4, P) == tuple(-x for x in primitive(4, Q))
    rows = []
    for j in range(1, 31):
        d = 30 // gcd(30, j)
        f = primitive(d, square(21))
        g = primitive(d, square(22))
        overlap = any(tuple(g[i * a % d] for i in range(d)) == f for a in units(d))
        # multiplication on the whole primitive layer, retaining multiplicity
        weights = [index(n, cyclo(d))[0] ** (8 // len(units(d))) for n in (21, 22)]
        rows.append([j, d, f == g, overlap, *weights])
    assert [j for j, d, h, b, n, r in rows if n != r] == [10, 15, 20]
    assert [j for j, d, h, b, n, r in rows if h] == [
        j for j, d, h, b, n, r in rows if d in (1, 6, 30)
    ]
    return rows


def smith(A):
    a = [list(w) for w in A]
    result = []
    while a:
        n = len(a)
        if not any(map(any, a)):
            return result + [0] * n
        while True:
            _, i, j = min(
                (abs(x), i, j) for i, w in enumerate(a) for j, x in enumerate(w) if x
            )
            a[i], a[0] = a[0], a[i]
            for w in a:
                w[j], w[0] = w[0], w[j]
            if a[0][0] < 0:
                a[0] = [-x for x in a[0]]
            pivot = a[0][0]
            for i in range(1, n):
                q = a[i][0] // pivot
                a[i] = [x - q * y for x, y in zip(a[i], a[0], strict=True)]
            if any(w[0] for w in a[1:]):
                continue
            for i in range(1, n):
                q = a[0][i] // pivot
                for w in a:
                    w[i] -= q * w[0]
            if any(a[0][1:]):
                continue
            fault = next((w for w in a[1:] if any(x % pivot for x in w)), None)
            if fault is None:
                break
            a[0] = [x + y for x, y in zip(a[0], fault, strict=True)]
        result.append(pivot)
        a = [w[1:] for w in a[1:]]
    return result


def multiply_index(f, g):
    # Multiplication by f on Z[X]/g in the monomial basis, transposed.
    A = [divmod_monic((0,) * i + tuple(f), g)[1] for i in range(len(g) - 1)]
    f = smith(A)
    v = 1
    for x in f:
        v *= x
    return [v, [x for x in f if x != 1]]


def index(n, g):
    return multiply_index(cyclo(n), g)


def integral():
    g = cyclo(30)
    full = (-1,) + (0,) * 29 + (1,)
    f = minus(tuple(enumerate(cyclo(21))), tuple(enumerate(cyclo(22), 1)))
    q, r = divmod_monic([dict(f).get(i, 0) for i in range(13)], g)
    assert not any(r) and q == (1, -3, 4, -3, 1)
    result = {
        "primitive": [index(n, g) for n in (21, 22)],
        "full": [index(n, full) for n in (21, 22)],
        "normal": multiply_index(q, g),
        "ordinary": multiply_index([i * dict(f).get(i, 0) for i in range(1, 13)], g),
    }
    assert result["primitive"] == [[1, []], [1, []]]
    assert result["full"] == [[49, [7, 7]], [11, [11]]]
    assert result["normal"] == [25, [5, 5]]
    return result


def knots():
    m = 24
    P, Q = centered(15), centered(35)
    assert primitive(m, Q) == tuple(-x for x in primitive(m, sparse(P, P)))
    assert primitive(m, square(15)) == primitive(m, [(0, 2), (2, -1), (-2, -1)])
    ans = []
    for n in (15, 35):
        A = primitive(m, centered(n))
        B = primitive(m, square(n))
        ans.append([n, stab(A), stab(B)])
    assert [len(z) for n, A, B in ans for z in (A, B)] == [2, 4, 4, 4]
    return ans


def heldout():
    new = (47, 53, 59, 61, 67, 71)
    tied = []
    for q in (7, 23, 37, *new):
        for r in (11, 19, 41, *new):
            eq = primitive(30, square(3 * q)) == primitive(30, square(2 * r))
            # Both of the zero marks would give another, trivial tie.
            if eq and primitive(30, square(3 * q)) != primitive(30, [(0, 1)]):
                tied.append((q, r))
    assert tied == [(q, r) for q in (7, 23, 37, 53, 67) for r in (11, 19, 41, 71)]
    return tied


def run():
    trials = [types(m) for m in range(2, 31)]
    return {
        "residue_classes": [t[:2] for t in trials],
        "partial": [[m, l] for m, s, l, e in trials if l],
        "extra": [[m, e] for m, s, l, e in trials if e],
        "clocks": times(),
        "integral": integral(),
        "signed": knots(),
        "heldout": heldout(),
    }


if __name__ == "__main__":
    replay("niven_repair", run)
