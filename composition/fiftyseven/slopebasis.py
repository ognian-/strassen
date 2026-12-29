"""Integral slope bases, changes of at most four, and compulsory restoration."""

from itertools import combinations
from math import comb, gcd
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ._annular import loss, project, table
from .closing import compile_solver

MOD = (1 << 61) - 1
# Obtained by binary pivoting followed by the two-supplement test.
SITES = [
    102,
    92,
    47,
    37,
    95,
    59,
    38,
    108,
    36,
    81,
    109,
    50,
    111,
    63,
    89,
    99,
    94,
    53,
    76,
    105,
    93,
    75,
    40,
    82,
]


def determinant(U):
    if len(U) == 1:
        return U[0][0]
    return sum(
        (1 - 2 * (i % 2)) * x * determinant([r[:i] + r[i + 1 :] for r in U[1:]])
        for i, x in enumerate(U[0])
    )


def changes(exe, D, V, k, limit):
    n, m = len(V), len(V[0])
    assert limit < MOD // 2
    arg = " ".join(
        map(str, [n, m, k, pow(D, -1, MOD), limit, *[x % MOD for r in V for x in r]])
    )
    lines = check_output([exe], input=arg, text=True).splitlines()
    trials, hits = map(int, lines.pop().split())
    assert trials == comb(n, k) * comb(m, k) and hits == len(lines)
    results = []
    for line in lines:
        v, *indices = map(int, line.split())
        p, q = indices[:k], indices[k:]
        z = abs(determinant([[V[i][j] for j in q] for i in p]))
        t, r = divmod(z, D ** (k - 1))
        assert not r and v == min(t % MOD, -t % MOD)
        if 0 < t <= limit:
            results.append((t, p, q))
    return {
        "visits": trials,
        "hits": hits,
        "actual": len(results),
        "best": min(results, default=None),
    }


def near(exe, A, I):
    D, Y = project(A, I)
    U = sorted(set(A) - set(I))
    V = [Y[i] for i in U]
    one = min((abs(x), i, j) for i, r in enumerate(V) for j, x in enumerate(r) if x)
    two = min(
        (abs(a[c] * b[d] - a[d] * b[c]) // D, [i, j], [c, d])
        for (i, a), (j, b) in combinations(enumerate(V), 2)
        for c, d in combinations(range(len(I)), 2)
        if a[c] * b[d] != a[d] * b[c]
    )
    bound = min(D, one[0], two[0])
    later = []
    for k in (3, 4):
        r = changes(exe, D, V, k, bound)
        if r["best"]:
            v, p, q = r["best"]
            J = I.copy()
            for a, b in zip(p, q, strict=True):
                J[b] = U[a]
            assert project(A, J)[0] == v
            bound = v
            r["square"] = J
        later.append(r)
    return {
        "square": I,
        "others": U,
        "det": D,
        "first": one,
        "second": two,
        "later": later,
        "least": bound,
    }


def bezout(D, g):
    v = D
    coef = []
    for u in g:
        t = gcd(v, u)
        b = pow(u // t, -1, v // t)
        a = (t - u * b) // v
        v = t
        coef = [(x * a) % D for x in coef] + [b]
    assert v == 1 and sum(a * b for a, b in zip(g, coef, strict=True)) % D == 1 % D
    return coef


def receipt(A, H):
    n = len(H) - 1
    augmented = A | {-j - 1: [int(i == j) for i in range(n)] for j in range(n)}
    for h in H[::-1]:
        I = [u for u in H if u != h]
        base = project(augmented, I)
        if base:
            break
    D, Y = base
    z = Y[I[0]][0]
    assert D == abs(z)
    g = Y[h]
    c = bezout(D, g)
    M = [A[i] for i in I + [h]]
    price = 0
    worst = None
    for j in range(n):
        p = Y[-j - 1]
        x = sum(a * b for a, b in zip(c, p, strict=True)) % D
        u = [(k - x * r) // z for k, r in zip(p, g, strict=True)] + [x]
        row = [
            sum(a * b for a, b in zip(u, col, strict=True))
            for col in zip(*M, strict=True)
        ]
        assert row == augmented[-j - 1]

        # All responses are translates along this primitive relation.
        def step(i, u=u):
            return [q + i * v for q, v in zip(u, g + [-z], strict=True)]

        def cost(i):
            return max(map(abs, step(i)))

        k = 0
        for sign in (-1, 1):
            while cost(k + sign) < cost(k):
                k += sign
        if cost(k) > price:
            price = cost(k)
            worst = [j, step(k)]
    return {"basis": I, "extra": h, "index": D, "price": price, "response": worst}


def run(times, inputs):
    A, I = table()
    with TemporaryDirectory() as loc:
        exe = compile_solver(loc, "_slopes")
        t = perf_counter()
        ball = near(exe, A, I)
        times["four"] = perf_counter() - t
    D, Y = project(A, SITES[:-2])
    G, H = (Y[i] for i in SITES[-2:])
    assert gcd(D, *G) == gcd(D, *H) == 1 and loss(D, G, H) == 0
    records = []
    for h in SITES:
        R = receipt(A, [i for i in SITES if i != h])
        records.append([h, R])
    return {
        "local": ball,
        "losses": records,
        "least": min((r["price"], h) for h, r in records),
        "worst": max((r["price"], h) for h, r in records),
    }
