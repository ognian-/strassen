"""All angular transitions of the two repeated octonion queries."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import product

from sympy import Poly, Rational, symbols

from ..lvi_pilot import triples
from ..lvi_pilot.transport import dot, mul

END = Q(3, 7)
WORDS = list(product(range(2), repeat=5))


def discriminant(a, b):
    return 256 * (a**3 + b**3 + a * a * b * b) + 288 * a * b - 27


def rotate(v, p, q):
    # Return (p^2+q^2) times the vector for tan(theta/2)=p/q.
    t = p * p + q * q
    x = list(triples.scale(t, v))
    x[1] = (q * q - p * p) * v[1] - 2 * p * q * v[3]
    x[3] = (q * q - p * p) * v[3] + 2 * p * q * v[1]
    return tuple(x)


def forms(bits):
    marks = triples.frame(bits)

    def calc(q, p):
        u = [rotate(x, p, q) for x in marks]
        return [dot(mul(a, b), c) for a, b, c in (u[:3], u[2:])]

    x, y, z = calc(1, 0), calc(0, 1), calc(1, 1)
    result = []
    for a, b, c in zip(x, y, z, strict=True):
        assert c % 4 == 0
        # The alternating form has at most one rotating index, except
        # for the invariant area of the plane.
        result.append((a, c // 4 - a - b, b))
    for p, q in ((3, 7), (2, 9)):
        assert calc(q, p) == [
            (a * q * q + t * p * q + b * p * p) * (p * p + q * q) ** 2
            for a, t, b in result
        ]
    return result


def event(x, A, B):
    den = 80 * (1 + x * x) ** 2
    a, b = [24 * (1 + x * x) ** 2 - (u + v * x + w * x * x) ** 2 for u, v, w in (A, B)]
    return (
        256 * ((a**3 + b**3) * den + a * a * b * b) + 288 * a * b * den**2 - 27 * den**4
    )


def degree(keys, n=5):
    return sum((-1) ** (n - i.bit_count()) for i in keys)


def sweep(tables):
    x = symbols("t")
    data = []
    factors = {}
    targets = defaultdict(set)
    for i, (A, B) in enumerate(tables):
        polynomial = Poly(event(x, A, B), x)
        data.append(tuple(map(int, polynomial.all_coeffs())))
        assert polynomial.eval(0) and polynomial.eval(Rational(3, 7))
        for f, e in polynomial.factor_list()[1]:
            k = tuple(map(int, f.all_coeffs()))
            targets[k].add(i)
            if k not in factors:
                factors[k] = [
                    (Q(a), Q(b))
                    for (a, b), m in f.intervals(
                        eps=Rational(1, 10**11), inf=0, sup=Rational(3, 7)
                    )
                ]
    roots = sorted((a, b, k) for k, lst in factors.items() for a, b in lst)

    def side(x):
        return [i for i, L in enumerate(data) if positive(L, x)]

    prev = side(Q(0))
    events = []
    edge = Q(0)
    for j, (a, b, k) in enumerate(roots):
        assert edge < a <= b < END
        assert side((edge + a) / 2) == prev
        edge = b
        at = [i for i in prev if i not in targets[k]]
        right = side((b + (roots[j + 1][0] if j + 1 < len(roots) else END)) / 2)
        assert set(prev) ^ set(right) <= targets[k]
        events.append(
            {
                "root": [str(a), str(b)],
                "coeff": k,
                "vanish": sorted(targets[k]),
                "degrees": list(map(degree, [prev, at, right])),
                "right": right,
            }
        )
        prev = right
    assert prev == side(END)
    return events


def positive(coeff, x):
    val = 0
    for v in coeff:
        val = x * val + v
    return val > 0


def pair(tables, x):
    return [
        tuple((24 - ((u + v * x + w * x * x) / (1 + x * x)) ** 2) / 80 for u, v, w in P)
        for P in tables
    ]


SCALE = 10**14


def ceil(x):
    return -((-x.numerator) // x.denominator)


def certify(values, eps, steps=80):
    """Trapping discs or outward rounded escape, even with complex errors."""
    n = len(values)
    D = SCALE
    assert min(values) >= 0 and max(values) + eps < 1
    lower = [int(x * D) for x in values]
    upper = [ceil(x * D) for x in values]
    e = ceil(eps * D)
    r = 0
    for _ in range(steps):
        discs = [r]
        for x in upper:
            r = (r * r + D - 1) // D + x + e + 1
            if r >= 2 * D:
                break
            discs.append(r)
        if r >= 2 * D:
            break
        if r <= discs[0]:
            return [0, discs[:-1]]
        r += D // 10000
    exits = []
    for phase in range(n):
        lo = hi = err = 0
        for j in range(steps):
            i = (phase + j) % n
            err = ((2 * hi + err) * err + D - 1) // D + e
            lo, hi = lo * lo // D + lower[i], (hi * hi + D - 1) // D + upper[i]
            if lo - err > 2 * D:
                exits.append([j + 1, lo - err])
                break
            if hi > 100 * D or err > D:
                return None
        else:
            return None
    return [1, exits]


def stability(tables):
    assert max(max(map(abs, L)) for P in tables for L in P) <= 6
    vals = pair(tables, END)
    for k in range(8, 28):
        tests = []
        for a, b in vals:
            trial = certify([a, b], triples.EPS + Q(8, 2**k))
            if trial is None:
                break
            assert trial[0] == int(discriminant(a, b) > 0)
            tests.append(trial)
        if len(tests) == len(vals):
            return {"power": k, "scale": SCALE, "proof": tests}
    raise AssertionError("certificate too coarse")


def transported():
    # R has denominator 29. Evaluate R(R^-1 x R^-1 y) with scale explicit.
    def back(x):
        y = rotate(x, -3, 7)
        assert all(u % (58 * 29) == 0 for u in y)
        return tuple(u // (58 * 29) for u in y)

    for word in WORDS:
        vs = triples.frame(word)
        frames = list(map(triples.tilt, vs))
        assert list(map(back, frames)) == vs
        for i in [0, 2]:
            a, b, c = frames[i : i + 3]
            v = triples.tilt(mul(back(a), back(b)))
            assert dot(v, c) == 29**2 * dot(mul(vs[i], vs[i + 1]), vs[i + 2])
    return len(WORDS) * 2


def run(times, inputs):
    tables = [forms(bits) for bits in WORDS]
    events = sweep(tables)
    return {
        "tables": tables,
        "events": events,
        "uniform": stability(tables),
        "transported": transported(),
    }
