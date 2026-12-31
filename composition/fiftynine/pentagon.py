"""A four-site restriction on the two pentagons. All entries live in Z[phi]."""

from dataclasses import dataclass
from itertools import product
from math import prod

R = (9, 5, 11, 1, 6)
S = (8, 7, 9, 4, 2)


@dataclass(frozen=True)
class Golden:
    a: int
    b: int = 0

    def __add__(self, x):
        if isinstance(x, int):
            return Golden(self.a + x, self.b)
        return Golden(self.a + x.a, self.b + x.b)

    __radd__ = __add__

    def __neg__(self):
        return Golden(-self.a, -self.b)

    def __sub__(self, x):
        return self + (-x)

    def __rsub__(self, x):
        return -self + x

    def __mul__(self, x):
        if isinstance(x, int):
            return Golden(self.a * x, self.b * x)
        return Golden(self.a * x.a + self.b * x.b, self.a * x.b + self.b * (x.a + x.b))

    __rmul__ = __mul__

    def conj(self):
        return Golden(self.a + self.b, -self.b)

    def recip(self):
        y = self.conj()
        d = self * y
        assert d.b == 0 and abs(d.a) == 1
        return y * d.a

    def pair(self):
        return [self.a, self.b]

    def __bool__(self):
        return bool(self.a or self.b)


phi = Golden(0, 1)
zero = Golden(0)


def H(x, y):
    return (-1) ** ((x & y).bit_count())


def pairs(w):
    return [
        (v ^ w[(i + 1) % 5], w[(i + 2) % 5] ^ w[(i + 4) % 5]) for i, v in enumerate(w)
    ]


def legs(w, t=phi):
    s, c = 2 * t - 1, t - 1
    assert t * c == Golden(1) and s * s == Golden(5)
    assert w in (R, S)
    a, b, k = (s, s * t, -c) if w == R else (-s * c, s, -t)
    U, V = ([[zero] * 16 for _ in range(7)] for _ in range(2))
    support = set(w)
    for i, (x, y) in enumerate(pairs(w)):
        support.update([x, y])
        U[i][x], U[i][y] = a, b
        V[i][x] = V[i][y] = Golden(1)
    assert support == set(range(1, 16))
    u, v = Golden(1), zero
    for x in w:
        assert u * u + c * u * v + v * v == Golden(1)
        M = [[1 + v, u + c * v], [u, 1 - v]]
        i, j = next(
            (i, j)
            for i, j in product(range(2), repeat=2)
            if abs((M[i][j] * M[i][j].conj()).a) == 1
        )
        for h in range(2):
            U[h + 5][x] = k * M[h][j]
            V[h + 5][x] = M[i][h] * M[i][j].recip()
        for i, j in product(range(2), repeat=2):
            assert U[i + 5][x] * V[j + 5][x] == k * M[i][j]
        u, v = -v, u + c * v
    assert (u, v) == (Golden(1), zero)
    return U, V


def outer(X, Y):
    return [
        [(i, j, x * y) for i, x in enumerate(u) if x for j, y in enumerate(v) if y]
        for u, v in zip(zip(*X), zip(*Y), strict=True)
    ]


def residual(left, right):
    out = {
        abcd: Golden(-5 * int(abcd[0] == abcd[1] and abcd[2] == abcd[3]))
        for abcd in product(range(7), repeat=4)
    }
    for x, P in enumerate(outer(*left)):
        for y, Q in enumerate(outer(*right)):
            for (a, b, p), (c, d, q) in product(P, Q):
                out[a, b, c, d] += H(x, y) * p * q
    return [[*idx, z.pair()] for idx, z in out.items() if z]


def run(times=None, inputs=None):
    assert all(
        H(x, y) == 1 - 2 * int((j - 2 * i) % 5 in (0, 1))
        for i, x in enumerate(R)
        for j, y in enumerate(S)
    )
    maps = [[legs(w, t) for t in (phi, phi.conj())] for w in (R, S)]
    bad = []
    for i, j in product(range(2), repeat=2):
        missing = residual(maps[0][i], maps[1][j])
        assert bool(missing) == (i != j)
        bad.append([i, j, len(missing), missing[:2]])
    mismatch = []
    for left, right in product((1, -1), repeat=2):
        # Reverse just the harmonic progressions. The effect on each residual
        # singleton is separable, with all scalar addresses untouched.
        factors = []
        for w, eps in ((R, left), (S, right)):
            A, B = legs(w)
            for a in A + B:
                a0 = a[:]
                for i, x in enumerate(w):
                    a[x] = a0[w[eps * i % 5]]
            factors.append((A, B))
        mismatch.append([left, right, len(residual(*factors))])
    return {
        "r": R,
        "s": S,
        "direct": pairs(R),
        "dual": pairs(S),
        "maps": [[[e.pair() for e in row] for row in a] for f in maps for a in f[0]],
        "equations": prod([7] * 4),
        "root_choices": bad,
        "reversals": mismatch,
    }
