"""Two variable translated endpoints and their simultaneous integral normalizations."""

from collections import Counter
from itertools import product
from math import comb
from time import perf_counter

VALUES = (-2, -1, 0, 1, 2, 3, 4, 7)
SIZES = (3, 9, 27)


def val(n, p, cap=1000):
    if n == 0:
        return cap
    if p == 2:
        return (n & -n).bit_length() - 1
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def convolution(x, y, j):
    return [sum(x[k] * y[i - k] for k in range(i + 1)) for i in range(j + 1)]


def inverse(a, b, j):
    return convolution(*([comb(j + i - 1, i) * u**i for i in range(j + 1)] for u in (a, b)), j)


def forward(a, b, j):
    return convolution(
        *([comb(j, i) * (-u) ** i * 6 ** (j - i) for i in range(j + 1)] for u in (a, b)), j
    )


def profile(s, p):
    d = 2 * (len(s) - 1)
    out = []
    best = 0
    for i, x in enumerate(s):
        best = max(best, d + i - val(x, p))
        out.append(best)
    return out


def theorem(a, b, j, p):
    """Two endpoint exponents immediately before and at the marked coefficient."""
    if p == 3:
        s = val(j, p)
        assert j == 3**s
        if a % 3 == b % 3 == 0:
            return [2 * j] * 2
        prior = 3 * j - s - 1
        return [prior, 3 * j if (a + b) % 3 else prior]
    assert p == 2 and j >= 3 and j % 2
    if (a + b) % 2:
        threshold = 3 * j - j.bit_count() + 1
        return [threshold - 1, threshold]
    if not a % 2:
        return [2 * j] * 2
    bound = max(2 * j + 2 * i - val(comb(j + i - 1, i), 2) for i in range((j + 1) // 2))
    return [bound] * 2


def smith(matrix, p, cap):
    """Eliminate over Z/p^cap, recording cap for any zero diagonal."""
    mod = p**cap
    mat = [[v % mod for v in row] for row in matrix]
    answer = []
    while mat and mat[0]:
        v, r, c = min(
            (val(x, p, cap), i, j) for i, row in enumerate(mat) for j, x in enumerate(row)
        )
        if v == cap:
            answer.extend([cap] * min(len(mat), len(mat[0])))
            break
        w = mat.pop(r)
        u = p**v
        h = pow(w[c] // u, -1, mod)
        w = [x * h % mod for x in w]
        assert w[c] == u
        for i, row in enumerate(mat):
            t = row[c] // u
            assert row[c] == t * u
            mat[i] = [(x - t * y) % mod for k, (x, y) in enumerate(zip(row, w)) if k != c]
        answer.append(v)
    return answer


def matrix(g, n):
    return [[g[i - k] if i >= k else 0 for k in range(n)] for i in range(n)]


def local(s, p, e, k):
    d = 2 * (len(s) - 1)
    mod = p**k
    answer = []
    for i, x in enumerate(s):
        gap = d + i - e
        if gap > 0 and x % p**gap:
            return None
        x = x // p**gap if gap >= 0 else x * p ** (-gap)
        answer.append(x * pow(6 // p, -d - i, mod) % mod)
    return answer


def edits(a, b, j, p):
    s = inverse(a, b, j)
    g = forward(a, b, j)
    e = profile(s, p)[-1]
    result = Counter()
    examples = {}
    for k in (1, 2, 3):
        q = p**k
        base = local(s, p, e, k)
        for u, v in product(range(p), repeat=2):
            x, y = a + q * u, b + q * v
            high = inverse(x, y, j)
            top = local(high, p, e, k + 1)
            assert all((c - z) % q == 0 for c, z in zip(g, forward(x, y, j)))
            status = (
                "infeasible"
                if top is None
                else "changed"
                if [t % q for t in top] != base
                else "same"
            )
            style = "repeated" if u == v else "fresh"
            if top is not None:
                recomposed = convolution(top, forward(x, y, j), j)
                assert [z % (q * p) for z in recomposed] == [p**e % (q * p)] + [0] * j
            if status != "same":
                examples.setdefault(style + "/" + status, [k, u, v, base, top])
            result[style + "/" + status] += 1
    return result, examples


def run(times, inputs):
    logs = []
    for j in SIZES:
        start = perf_counter()
        for a, b in product(VALUES, repeat=2):
            s = inverse(a, b, j)
            g = forward(a, b, j)
            if a == b:
                assert s == [comb(2 * j + i - 1, i) * a**i for i in range(j + 1)]
            if a == -b:
                assert not any(s[1::2])
            levels = [profile(s, p) for p in (2, 3)]
            c = (2 ** levels[0][-1]) * (3 ** levels[1][-1])
            z = []
            for i, t in enumerate(s):
                x, y = divmod(c * t, 6 ** (2 * j + i))
                assert y == 0
                z.append(x)
            assert convolution(g, z, j) == [c] + [0] * j
            observations = []
            for p, level in zip((2, 3), levels):
                assert level[-2:] == theorem(a, b, j, p)
                before = smith(matrix(g, j), p, 3 * j + 2)
                after = smith(matrix(g, j + 1), p, 3 * j + 2)
                assert max(before) == level[-2] and max(after) == level[-1]
                assert sum(after) == (j + 1) * 2 * j
                bound = level[-1] - 1
                reduced = smith(matrix(g, j + 1), p, bound)
                assert reduced == [min(bound, v) for v in after]
                cap = matrix(g, j + 1) + [
                    [p**bound * int(i == k) for i in range(j + 1)] for k in range(j + 1)
                ]
                if j <= 9 or a == b:
                    assert smith(cap, p, 3 * j + 2) == reduced
                assert local(s, p, level[-1] - 1, 1) is None
                tests, examples = edits(a, b, j, p)
                observations.append(
                    dict(
                        prime=p,
                        levels=level,
                        smith=after,
                        previous=before,
                        capped=reduced,
                        support=[i for i, x in enumerate(z) if x % p],
                        tests=tests,
                        examples=examples,
                    )
                )
            logs.append(dict(j=j, a=a, b=b, measurements=observations, clearing=c, coeff=z))
        times[str(j)] = perf_counter() - start
    return logs
