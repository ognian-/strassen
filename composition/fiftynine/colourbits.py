"""A common loop and a pair of positive three-braid blocks, read at several primes."""

from itertools import product
from math import lcm, prod

from ._edge import A, B, I, alphabet, determinant, times, tr
from .boundaries import power


def mul(q, *seq):
    M = I
    for X in seq:
        M = tuple(x % q for x in times(M, X))
    return M


def inv(q, X):
    a, b, c, d = X
    f = pow(determinant(X), -1, q)
    return tuple(f * x % q for x in (d, -b, -c, a))


def root(u, p):
    return next(i for i in range(1, p) if (i * i - u) % p == 0)


def lift(data):
    """Simultaneous elementary matrices. a and b are the two positive crossings."""
    m = prod(data)
    blocks = []
    for p, X in data.items():
        a, b, c, d = X
        assert (determinant(X) - 1) % p == 0
        # First use one upper shear if necessary. Then lower,
        # diag(t,t^-1)=U(t)L(-1/t)U(t)U(-1)L(1)U(-1), upper.
        j = int(a % p == 0)
        t = (a + j * c) % p
        r = pow(t, -1, p)
        v = [-j, -c * r, t, r, t - 1, -1, -1 + (b + j * d) * r]
        f = (m // p) * pow(m // p, -1, p)
        blocks.append([z * f for z in v])
    word = []
    for k, L in enumerate(zip(*blocks, strict=True)):
        h = sum(L) % m
        if not h:
            continue
        s = "ab"[k % 2]
        if word and word[-1][0] == s:
            word[-1][1] += h
        else:
            word.append([s, h])
    # Compute the actual integral block before reducing it again.
    H = I
    for c, h in word:
        H = times(H, (1, h, 0, 1) if c == "a" else (1, 0, -h, 1))
    assert determinant(H) == 1
    assert all(mul(p, H) == mul(p, X) for p, X in data.items())
    return H, word


def common(primes):
    data = {}
    D = 1
    for p in primes:
        i = root(-1, p)
        # r=-i d^2 in the ordered eigenframe.
        d = next(x for x in range(1, p) if pow(-i * x * x, 2 * D, p) != 1)
        V = (1, 1, -i, i)
        M = (d, 1, 0, pow(d, -1, p))
        data[p] = mul(p, V, inv(p, M), inv(p, V))
        D *= p - 1
    L, _ = lift(data)
    H = alphabet(L)
    blocks = []
    for s in [1, -1]:
        R = {2: times(B, A), 3: I}
        for p in primes:
            u = pow(root(2, p), -1, p)
            R[p] = tuple(u * x % p for x in H[s])
        blocks.append(lift(R))
    return L, blocks


def recipe(primes):
    n = lcm(3, *(p - 1 for p in primes))
    M = prod(primes)
    D = 1
    k = 1
    count = [1, 0]
    steps = []
    for p in primes:
        i = root(-1, p)
        d = next(x for x in range(1, p) if pow(-i * x * x, 2 * D, p) != 1)
        ratio = pow(-i * d * d, D, p)
        assert ratio not in [1, p - 1]
        u = M // p
        v = u * (-pow(ratio, -1, p) % p)
        a = p - 1
        steps.append([p, ratio, a, u, v])
        D *= a
        k = a * k + (u + v) * 2 * n
        count = [a * count[0] + (u + v) * 2 * (n - 2), a * count[1] + 4 * (u + v)]
        assert sum(count) == k and k % 3 == 1
    return n, steps, count


def code(q, X, Y, N, steps, bits):
    Z = power(mul(q, Y, power(X, N - 2, q), Y), 2, q)
    for t, (_, _, a, u, v) in zip(bits, steps, strict=True):
        seq = [power(X, a - 1, q), power(Z, u, q), X, power(Z, v, q)]
        X = mul(q, *(seq[::-1] if t else seq))
    return X


def universal(primes):
    L, blocks = common(primes)
    H = alphabet(L)
    N, steps, count = recipe(primes)
    cost = sum(a * sum(h for _, h in b[1]) for a, b in zip(count, blocks, strict=True))
    cases = []
    samples = [(q, (2, 1, -4, 3), (5, 7, 0, 0)) for q in [7, 80, 209, 65537]] + [
        (65537, (3, -1, 2, 2), (4, 1, -1, 5))
    ]
    traces = set()
    for bits in product([0, 1], repeat=len(primes)):

        def braid(q, bits=bits):
            return code(q, blocks[0][0], blocks[1][0], N, steps, bits)

        assert tr(braid(2)) % 2 == 1 and braid(3) == I
        checks = []
        for p, b in zip(primes, bits, strict=True):
            X = code(p, H[1], H[-1], N, steps, bits)
            Y = braid(p)
            assert X == Y and (X != I) == bool(b)
            assert tr(X) % p == 2 and determinant(X) % p == 1
            checks.append([X, p ** (2 - b), p ** (3 - b)])
        traces.add(tuple(tr(code(q, X, Y, N, steps, bits)) % q for q, X, Y in samples))
        cases.append([bits, checks])
    assert len(traces) == 1
    return {
        "link": L,
        "blocks": blocks,
        "counts": count,
        "crossings": cost,
        "period": N,
        "steps": steps,
        "records": cases,
        "checks": next(iter(traces)),
    }


def run(times=None, inputs=None):
    return [universal([17]), universal([17, 41, 113])]
