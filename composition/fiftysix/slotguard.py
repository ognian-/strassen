"""Price the orientation data used by the guard, then replay on actual seven-bit blocks."""

from collections import Counter
from math import gcd

from .compasspairs import alt, least, pair, power

A = "0110111"
B = "0111011"


def charge(u):
    t = alt(u)
    n = len(t)
    h = pow(7, -1, n)
    e = [-sum(t[((i - 3 + j) * h) % n] for j in range(7)) for i in range(n)]

    def emit(word, i):
        return sum(e[(7 * i + j) % n] for j, b in enumerate(word) if b == "0")

    x = [emit(A, i) for i in range(n)]
    y = [emit(B, i) for i in range(n)]
    v = [b - a for a, b in zip(x, y, strict=True)]
    assert sum(x) == 2 * sum(e)
    assert v == [t[i] - t[(i + 1) % n] for i in range(n)]
    return e, v


def trace(v):
    cnt = Counter()
    for first in (0, 1):
        a, b = (
            (Counter(), Counter({v[0]: 1})) if first else (Counter({0: 1}), Counter())
        )
        for x in v[1:]:
            a, b = a + b, Counter({j + x: s for j, s in a.items()})
        cnt.update(a)
        if not first:
            cnt.update(b)
    return [sum(z * j**r for j, z in cnt.items()) for r in range(3)]


def compare(u, v):
    a, p = charge(u)
    b, q = charge(v)
    assert sum(a) == sum(b)
    x, y = trace(p), trace(q)
    d = [i - j for i, j in zip(power(alt(u)), power(alt(v)), strict=True)]
    c = [2 * d[i] - d[i - 1] - d[(i + 1) % len(u)] for i in range(len(u))]
    assert c == [i - j for i, j in zip(power(p), power(q), strict=True)]
    # Count completions between two prescribed occupied vertices.
    F = [0, 1]
    for _ in u:
        F.append(F[-1] + F[-2])
    paid = sum(F[h - 1] * F[len(u) - h - 1] * c[h] for h in range(1, len(u)))
    assert not c[0] and x[:2] == y[:2] and x[2] - y[2] == paid
    return {
        "size": len(u),
        "bill": sum(a),
        "scores": [a, b],
        "moments": [x, y],
        "difference": paid,
    }


def run(times, inputs):
    result = [compare(*least(16))]
    for m in (1, 3, 5, 9):
        assert gcd(m, 7) == 1
        row = compare(*pair(m))
        assert row["difference"] > 0
        result.append(row)
    return {"rows": result}
