"""Coxeter galleries on the actual seven purchases, with changes of frame."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from ..fiftyeight.exterior import installed
from ..fiftyseven.choicesbase import normalized

I = (1, 0, 0, 1)
J = (0, -1, 1, 0)
E = (0, 1, 1, 0)
D = (1, -2, 2, -1)
U = (1, 1, 0, 1)
S = (-1, 1, 0, 1)
T = (1, 0, 1, -1)
V = tuple(tuple(int(i == j) for j in range(4)) for i in range(4))
F = (-1, 0, 0, 1)
FORM = installed()


def mm(a, b):
    x, y, z, t = a
    u, v, w, l = b
    return (x * u + y * w, x * v + y * l, z * u + t * w, z * v + t * l)


def neg(a):
    return tuple(-x for x in a)


def inv(a):
    x, y, z, t = a
    d = x * t - y * z
    assert d == 1 or d == -1
    return tuple(d * j for j in [t, -y, -z, x])


def apply(a, b):
    return tuple(x * y for x in a for y in b)


def chart(B, C, Z=I):
    def linear(K, A):
        return sum(c * A[2 * i + j - 3] for (i, j), c in K.items())

    ans = []
    for a, b, _ in FORM:
        L = [linear(a, mm(x, B)) for x in V]
        M = [linear(b, mm(C, mm(y, Z))) for y in V]
        ans.append(apply(L, M))
    return ans


@lru_cache(maxsize=256)
def purchase(v, w):
    ans = chart(inv(v), v, inv(w))
    for j, (x, y) in enumerate(product(V, repeat=2)):
        val = tuple(
            sum(r[j] * z.get(ij, 0) for r, (_, _, z) in zip(ans, FORM, strict=True))
            for ij in product((1, 2), repeat=2)
        )
        assert mm(val, w) == mm(x, y)
    return ans


def field(k, l):
    # x^2 = k + l*x. Use only irreducible positive quadratic extensions.
    from math import gcd

    class Num(tuple):
        def __new__(cls, a=0, b=0, d=1):
            if isinstance(a, Q):
                assert b == 0 and d == 1
                a, d = a.numerator, a.denominator
            if d < 0:
                a, b, d = -a, -b, -d
            assert d
            if d > 1:
                g = gcd(a, b, d)
                a, b, d = a // g, b // g, d // g
            return tuple.__new__(cls, (a, b, d))

        def __neg__(self):
            a, b, d = self
            return Num(-a, -b, d)

        def __add__(self, other):
            a, b, d = self
            if isinstance(other, Num):
                r, s, f = other
                return Num(a * f + r * d, b * f + s * d, d * f)
            if isinstance(other, int):
                return Num(a + d * other, b, d)
            return self + Num(other)

        __radd__ = __add__

        def __sub__(self, other):
            return self + (-other)

        def __rsub__(self, other):
            return (-self) + other

        def __mul__(self, other):
            a, b, d = self
            if isinstance(other, int):
                return Num(a * other, b * other, d)
            if isinstance(other, Num):
                x, y, f = other
                return Num(a * x + k * b * y, a * y + b * x + l * b * y, d * f)
            return self * Num(other)

        __rmul__ = __mul__

        def reciprocal(self):
            a, b, d = self
            return Num(d * (a + l * b), -d * b, a * (a + l * b) - k * b * b)

        def __truediv__(self, q):
            if isinstance(q, Num):
                return self * q.reciprocal()
            return self * Q(1, q)

        def __rtruediv__(self, n):
            return n * self.reciprocal()

        def __bool__(self):
            return bool(self[0] or self[1])

        def __eq__(self, a):
            if isinstance(a, Num):
                return tuple.__eq__(self, a)
            return not self[1] and self[0] == a * self[2]

        def __hash__(self):
            return hash(tuple(self)) if self[1] else hash(Q(self[0], self[2]))

    return Num


def normalize(x):
    first = next(v for v in x if v)
    return tuple(y / Q(first) if isinstance(first, int) else y / first for y in x)


def basis(rows, base=None):
    M = {} if base is None else dict(base)
    add = []
    for i, x in enumerate(rows):
        r = list(x)
        for k, t in enumerate(r):
            if not t:
                continue
            if k not in M:
                M[k] = normalize(r)
                add.append(i)
                break
            for j, u in enumerate(M[k]):
                if u:
                    r[j] -= t * u
    return M, add


def gallery(m):
    if m == 3:
        return S, T
    if m == 4:
        return F, E
    k, l = (1, 1) if m == 5 else (3, 0)
    x = field(k, l)(0, 1)
    return (-1, x, 0, 1), (1, 0, x, -1)


def residual(M):
    # Evaluate residuals by reducing the 16 coordinate vectors once.
    free = [j for j in range(16) if j not in M]
    W = {}
    for j in reversed(range(16)):
        if j in M:
            W[j] = tuple(
                -sum(a * W[i][t] for i, a in enumerate(M[j]) if i > j and a)
                for t in range(len(free))
            )
        else:
            W[j] = tuple(int(j == i) for i in free)
    return list(map(W.get, range(16)))


def steps(seq):
    # B -> B W^{-1} acts invertibly on all products at once.
    M = {}
    visible = set()
    out = []
    for v in seq:
        Z = purchase(v, I)
        tags = {normalize(r) for r in Z}
        count = len(tags - visible)
        visible.update(tags)
        M, extra = basis(Z, M)
        out.append((v, [count, len(visible), len(M), extra], residual(M)))
    return out


def route(walk, W):
    out = []
    a, b, c, d = W
    skew = (b, d, -a, -c)
    for v, row, T0 in walk:
        # The isolated price is the previous exact transpose criterion.
        alone = 4 - int(v == mm(W, J) or v == neg(mm(W, J)))
        _, last = basis(
            [
                tuple(
                    sum(t * r for t, r in zip(skew, p, strict=True) if t and r)
                    for p in zip(*T0[j : j + 4], strict=True)
                )
                for j in range(0, 16, 4)
            ]
        )
        assert len(last) <= alone
        if not out:
            assert len(last) == alone
        out.append([alone, *row, last])
    return out


def walks(m):
    purchase.cache_clear()
    g = gallery(m)
    ways = []
    for j in range(2):
        seq = [I]
        for k in range(m):
            seq.append(mm(seq[-1], g[(k + j) % 2]))
        ways.append(seq)
    assert ways[0][-1] == ways[1][-1]
    pool = ways[0] + ways[1][1:-1]
    assert len(set(pool)) == 2 * m
    frames = [(h, mm(x, neg(J))) for h, x in enumerate(pool) if neg(x) not in pool[:h]]
    frames.append((-1, (1, 7, 0, 1)))
    panels = []
    steps0, steps1 = map(steps, ways)
    short = steps([ways[1][k] for k in [0, 1, m]])
    for h, W in frames + [(-2, I), (-3, U)]:
        a = route(steps0, W)
        b = route(steps1, W)
        c = route(short, W)
        panels.append([h, a, b, c])
    payments = []
    for j in range(2, m):
        row = []
        for t in range(m + 1):
            cells = {}
            for _, a, b, c in panels[:-2]:
                sig = tuple(z[0] for z in a[: t + 1]) + (b[1][0],)
                cells.setdefault(sig, set()).add(tuple(z[0] for z in b[2 : j + 1]))
            row.append(max(map(len, cells.values())))
        payments.append(row)
    purchase.cache_clear()
    return [m, panels, payments]


def phases():
    from ..fiftyeight.exterior import outer, requested
    from ..lix_pilot.tetrahedral import readouts
    from ._installed import base, twice

    ordinary = readouts(base, False)
    turn = twice()
    weights = [[[int(2 * x.get(i, 0)) for i in range(77)] for x in ordinary], turn]
    weights += [[[-v for v in t] for t in x] for x in weights]
    X = [I, J, neg(I), neg(J)]
    for k, Y in enumerate(X):
        inner = requested(k % 2 == 1)
        for z, (u, v) in enumerate(product(requested(False), inner)):
            row = outer(u, v, 16)
            test = weights[k][z]
            expect = 2 if k < 2 else -2
            for i in range(256):
                assert sum(
                    r * p.get(i, 0) for r, p in zip(test, base, strict=True) if r
                ) == expect * row.get(i, 0)
        assert mm(F, mm(Y, F)) == X[-k]
        for j in range(4):
            assert mm(X[j], Y) == X[(j + k) % 4]
    out = []
    for e in product(range(4), repeat=3):
        h = (0,) + e
        failures = [
            [i, j]
            for i, j in product(range(4), repeat=2)
            if (h[i] + h[j] - h[(i + j) % 4]) % 4
        ]
        values = [j for j in range(4) if (h[-j] - h[j] - 2 * j) % 4]
        out.append([h, values, failures, h[2] == 0, h[1] == h[3]])
    return out


def response(g):
    return [
        tuple(mm(mm(x, g), y)[i] for x, y in product(V, repeat=2)) for i in range(4)
    ]


def solve(A, rows):
    n = len(A)
    M, _ = basis([x + tuple(int(i == j) for j in range(n)) for i, x in enumerate(A)])
    assert len(M) == n
    out = []
    for row in rows:
        t = list(row) + [0] * n
        for j in range(len(row)):
            if not t[j]:
                continue
            t = [a - t[j] * u for a, u in zip(t, M[j], strict=True)]
        assert not any(t[: len(row)])
        out.append(tuple(-v for v in t[len(row) :]))
    return out


def metrics():
    R = mm(S, T)
    W = [I, R, mm(R, R), S, T, mm(R, S)]
    A = purchase(I, I)
    R0 = chart(R, R)
    C = A + [R0[j] for j in (0, 1, 2, 6)]
    K = A + [chart(mm(R, R), mm(R, R))[j] for j in (0, 3, 4, 5)]
    ordinary = response(I)
    balances = []
    for M in (C, K):
        coeff = solve(M, ordinary + response(D))
        assert all(Q(v).denominator == 1 for row in coeff for v in row)
        balances.append([list(map(int, p)) for p in coeff])
    wrong = []
    for H in (R, mm(R, R)):
        L = chart(H, H)
        wrong.append(len(basis(A + [L[i] for i in (0, 1, 2, 5)])[0]))
    assert wrong == [10, 9]
    coordinates = [tuple(int(i == j) for i in range(16)) for j in range(16)]
    _, J0 = basis(coordinates, basis(A)[0])
    B = A + [coordinates[i] for i in J0]
    table = []
    for t in (Q(0), Q(1, 65536), Q(1, 16)):
        Y = tuple(a + t * b for a, b in zip(D, E, strict=True))
        frames = [mm(h, mm(Y, inv(h))) for h in W]
        arrays = ordinary + [row for f in frames for row in response(f)]
        upright = solve(B, arrays)
        gain = max(sum(map(abs, row)) for row in upright)
        assert gain <= 100
        chart_errors = []
        for h, f in zip(W, frames, strict=True):
            r = mm(h, mm(D, inv(h)))
            assert r in (D, neg(D))
            chart_errors.append(sum((a - b) ** 2 for a, b in zip(f, r, strict=True)))
        if t:
            # One polynomial expression per coefficient row from the three
            # rotation conjugates. The ordinary output is exact.
            inverse = solve([I, *frames[:3]], V)
            witness = sum(sum(map(abs, row[1:])) ** 2 for row in inverse) * 4
            lower = int(witness < Q(1000**2))
        else:
            inverse = []
            witness = lower = 0
        table.append(
            [
                str(t),
                str(gain),
                str(max(chart_errors)),
                [list(map(str, k)) for k in inverse],
                str(witness),
                lower,
            ]
        )
    return {"misplaced": wrong, "integer": balances, "coordinate": J0, "prices": table}


def run(times=None, inputs=None):
    return normalized(
        {
            "walks": [walks(m) for m in range(3, 7)],
            "metric": metrics(),
            "phases": phases(),
        }
    )
