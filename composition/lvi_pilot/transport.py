"""One octonion connection on both LV paths, with marked seam readouts."""

from fractions import Fraction as Q
from itertools import pairwise

from .guardlength import WORDS


def add(x, y):
    return tuple(a + b for a, b in zip(x, y, strict=True))


def scale(a, x):
    return tuple(a * u for u in x)


def conj(x):
    return x[:1] + scale(-1, x[1:])


def mul(x, y):
    """Theory 315, right second coordinate."""
    n = len(x) // 2
    if n == 0:
        return (x[0] * y[0],)
    a, b = x[:n], x[n:]
    c, d = y[:n], y[n:]
    return add(mul(a, c), scale(-1, mul(conj(d), b))) + add(mul(d, a), mul(b, conj(c)))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def norm(x):
    return dot(x, x)


E = tuple(tuple(int(i == j) for j in range(8)) for i in range(8))
# Signed images of e1 through e7. Every map fixes e0.
I = tuple(range(1, 8))
A = (1, 2, 3, 5, -4, 7, -6)
B = (1, 4, 5, 2, 3, -6, -7)
C = (1, 2, 3, 6, -7, -4, 5)


def act(g, x):
    out = list(x)
    for i, j in enumerate(g, 1):
        out[abs(j)] = x[i] if j > 0 else -x[i]
    return tuple(out)


def compose(g, h):
    return tuple(g[k - 1] if k > 0 else -g[-k - 1] for k in h)


def inverse(g):
    out = [0] * 7
    for i, j in enumerate(g, 1):
        out[abs(j) - 1] = i if j > 0 else -i
    return tuple(out)


def automorphism(g):
    return sorted(map(abs, g)) == list(I) and all(
        act(g, mul(x, y)) == mul(act(g, x), act(g, y)) for x in E for y in E
    )


def path(word):
    sites = [(0, 0)]
    for j, letter in enumerate(word):
        for x, y in ((1, 0), (1 if letter == "A" else 3, 2), (3, 0), (4, 0)):
            sites.append((4 * j + x, y))
    return sites + [(0, 0)]


def edge(p, q):
    x, y = p
    u, v = q
    if x == u or y == v == 0:
        return I
    if u < x:
        return inverse(edge(q, p))
    g = I
    for k in range(x // 4, 1 + u // 4):
        for offset, jump in ((3, A), (5, B)):
            r = 4 * k + Q(offset, 2)
            if x < r < u and y + (v - y) * (r - x) / (u - x) > 1:
                g = compose(jump, g)
    return g


def gauge(p):
    # A common nonconstant change of frames on the physical cylinder.
    return (C, A, B, I)[(p[0] + p[1]) % 4]


def seam(x, a, b, d, quadratic):
    left, right = mul(mul(a, b), x), mul(a, mul(b, x))
    associator = add(left, scale(-1, right))
    if quadratic:
        left, right = mul(left, x), mul(right, x)
    return [norm(associator), norm(add(left, d)), norm(add(right, d))]


def experiment(word, quadratic, frame=lambda p: I):
    b = add(E[4], E[6]) if quadratic else E[4]
    marks = (E[1], b, E[3]) if quadratic else (E[1], E[2], E[7])
    start = add(scale(Q(1, 2), E[0]), b)
    c = norm(start)
    base = frame((0, 0))
    x = act(base, start)
    m = [act(base, v) for v in marks]
    h = I
    for p, q in pairwise(path(word)):
        t = compose(frame(q), compose(edge(p, q), inverse(frame(p))))
        h = compose(t, h)
        x = act(t, add(mul(x, x), scale(c, E[0])))
        assert x[0] == Q(1, 2) and norm(x) == c
        assert x == act(h, act(base, start))
    carried = seam(x, *(act(h, v) for v in m), quadratic)
    assert carried == seam(start, *marks, quadratic)
    return h, seam(x, *m, quadratic)


def run():
    assert all(map(automorphism, (A, B, C)))
    records = []
    for w in WORDS:
        crossings = [edge(p, q) for p, q in pairwise(path(w))]
        assert [x for x in crossings if x != I] == [A if i == "A" else B for i in w]
        readings = []
        for quad in (False, True):
            h, row = experiment(w, quad)
            k, check = experiment(w, quad, gauge)
            assert k == compose(C, compose(h, inverse(C)))
            assert row == check
            readings.append([str(t) for t in row])
        assert compose(h, h) == I
        records.append(
            {
                "word": w,
                "edges": len(crossings),
                "signed_images": list(h),
                "linear": readings[0],
                "quadratic": readings[1],
            }
        )
    return {
        "columns": ["associator_squared", "left_squared", "right_squared"],
        "trials": records,
    }
