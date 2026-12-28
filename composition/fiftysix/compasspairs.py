"""An order-eight formula for balanced unit steps with equal cyclic power."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations

from ..fiftyfive._moments import cycle

LOW = "222224242244"
HIGH = "222242224244"


def pair(m):
    def closed(w):
        s = tuple((int(x) - 3) * (-1) ** i for x in w for i in range(m))
        return tuple(v for a in s for v in (a, -a))

    return closed(LOW), closed(HIGH)


def alt(u):
    return tuple(x * y for x, y in zip(u, u[1:] + u[:1], strict=True))


def power(u):
    return tuple(
        sum(a * b for a, b in zip(u, u[i:] + u[:i], strict=True)) for i in range(len(u))
    )


def least(n):
    library = {}
    for s in combinations(range(n - 1), n // 2):
        u = tuple(1 if i in s else -1 for i in range(n))
        x = power(u)
        v = library.setdefault(x, u)
        if power(alt(u)) != power(alt(v)):
            return u, v
    return None


def mul(a, b):
    v = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            v[i + j] += x * y
    return v


def kernel():
    a = Q(1, 2)
    b = a * (a + 1) / 2
    P = b * (a + 1) * a
    # The incoming radial exponent at distance h is 16*2^-h.
    f = mul(mul([a, 4], [a + 1, 4]), mul([a + 1, 2], [a, 1]))
    assert f[0] == 2 * P
    K = [P * z for z in f[1:]]
    joint = b * (a + 1) * (a * (a + 1) * (a + 2) / 6) * (a + Q(3, 2)) * (a + Q(1, 4))
    return 2 * (joint - P * P), K


def formula(s):
    k, K = kernel()
    n = len(s)
    gap = s[2] * k
    for j, c in enumerate(K, 1):
        gap += (
            c
            * sum(s[t % n] * Q(1, 2 ** (j * t)) for t in range(3, n + 3))
            / (1 - Q(1, 2 ** (n * j)))
        )
    return gap


def deck(x, k):
    return Counter((x + x)[i : i + k] for i in range(len(x)))


def certify(u, v, m=0):
    assert not sum(u) and not sum(v) and power(u) == power(v)
    assert u[-1] == v[-1] == -1
    d = tuple(a - b for a, b in zip(power(alt(u)), power(alt(v)), strict=True))
    h = next(i for i, x in enumerate(d) if x)
    if m:
        assert d[h] == 8 and h == 4 * m
        assert deck(u, 4 * m + 1) == deck(v, 4 * m + 1)
        assert deck(u, 4 * m + 2) != deck(v, 4 * m + 2)
    pred = formula(d)
    row = {
        "n": len(u),
        "u": u,
        "v": v,
        "differences": [[i, a] for i, a in enumerate(d) if a],
        "predicted": str(pred),
    }
    if m <= 1:
        a, b = cycle(u, 8), cycle(v, 8)
        out = [
            Q(str(g.get(0, (0,))[0] - f.get(0, (0,))[0]))
            for g, f in zip(a, b, strict=True)
        ]
        row["actual"] = list(map(str, out))
        assert not any(out[:8])
        assert out[8] == pred, (len(u), out[8], pred, out[8] - pred)
    return row


def run(times, inputs):
    result = []
    for n in range(4, 17, 2):
        p = least(n)
        if p:
            result.append(certify(*p))
    for k in [1, 3, 5, 9]:
        result.append(certify(*pair(k), k))
    return {"kernel": list(map(str, [kernel()[0], *kernel()[1]])), "tests": result}
