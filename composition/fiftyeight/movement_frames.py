"""Independent angular and displacement clocks on the 49 labels. Joined moving frames."""

from fractions import Fraction as Q
from itertools import product

from ..fiftyseven import _tracelimit as cl
from ..fiftyseven.horizons_geometry import loops, octonion
from ..fiftyseven.raykeys import antisym, moments, r
from ..fiftyseven.raywalk import quote, tariffs

WORD = "ABAAABABBBBA"


def energy(w, s, h):
    E = r.energy(w)
    return [E[(s * i + 4) % 49] - E[(s * i + 4 - h) % 49] for i in range(49)]


def lags(s, h):
    w = WORD
    u = r.star(w)
    assert w.count("A") == w.count("B") == 6 and u != w
    t = energy(w, s, h)
    v = energy(u, s, h)
    q = pow(s, -1, 49) * (h - 10) % 49
    assert v == [-t[(q - i) % 49] for i in range(49)]
    A = r.trace(t)
    B = r.trace(v)
    assert {-a: b for a, b in A.items()} == B
    D = antisym(A)
    M = moments(D, 4)
    start, end = r.sign(M[1]), r.sign(D[-1][1])
    bound = cl.upper(D, int(start != end))
    assert bound[:2] == [int(start != end), 3]
    crossing = None
    if start != end:
        n = 4096
        a, b = n, n * 16
        assert cl.evaluate(D, b, n) == end
        while b - a > 1:
            k = (a + b) // 2
            y = cl.evaluate(D, k, n)
            assert y
            if y == start:
                a = k
            else:
                b = k
        assert a > n and cl.evaluate(D, a, n) == start
        crossing = [a, b, n]

    def first(x, y):
        return next(i + 1 for i, (l, m) in enumerate(zip(x, y, strict=True)) if l != m)

    hidden = max(
        first(t[i:] + t[:i], v[j:] + v[:j]) for i, j in product(range(49), repeat=2)
    )
    basis = max(first(t[i:] + t[:i], v[i:] + v[:i]) for i in range(49))
    return [s, h, q, M, bound, crossing, tariffs(A, 2), [first(t, v), basis, hidden]]


def axis(u):
    v = u * u
    c = (1 - v) / (1 + v)
    s = 2 * u / (1 + v)
    assert c * c + s * s == 1
    return c, s


def verify(u):
    c, s = axis(u)

    def rotate(j):
        a, b = j // 4 * 4, j % 4
        if b == 1:
            return {a + 1: c, a + 2: s}
        if b == 2:
            return {a + 1: -s, a + 2: c}
        return {j: 1}

    for i, j in product(range(8), repeat=2):
        t, k = octonion(i, j)
        direct = [0] * 8
        other = [0] * 8
        for b, z in rotate(k).items():
            direct[b] = z * t
        for a, x in rotate(i).items():
            for b, y in rotate(j).items():
                t, k = octonion(a, b)
                other[k] += x * y * t
        assert direct == other
    # Characteristic polynomial of (I-e1 e1*)+(I-uu*).
    a, b, d = 1 - c * c, -c * s, 2 - s * s
    assert a + d == 2 and a * d - b * b == (1 - c) * (1 + c)
    return [str(u), str(c), str(s), str(1 - c), str(1 + c)]


def frame():
    controls = loops()
    tests = [verify(Q(j, 4)) for j in range(-4, 5)]

    def assoc(i, j, h):
        a, k = octonion(i, j)
        b, k = octonion(k, h)
        c, l = octonion(j, h)
        d, l = octonion(i, l)
        assert k == l
        return [a * b - c * d, k]

    assert assoc(1, 2, 3)[0] == 0 and assoc(1, 2, 4) == [2, 7]
    dims = []
    for d, r1, r2 in product((1, 2, 3, 4), (1, 2, 3), (1, 2, 3)):
        dims.append([d, r1, r2, str(Q(1, d)), str(Q(1, min(r1, r2)))])
    return {"controls": len(controls), "samples": tests, "exponents": dims}


def run(times, inputs):
    w = WORD
    return {
        "word": w,
        "signs": [lags(s, h) for s, h in product((12, 13, 4), (1, 2))],
        "control": quote([(w, 0), (r.star(w), 1)]),
        "frame": frame(),
    }
