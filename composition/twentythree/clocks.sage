"""Run as Python inside Sage. The imported analytic evaluation uses Arb."""

from fractions import Fraction as Q
import sys
import json
from functools import lru_cache
from sage.all import RealBallField, matrix


# Same XI kernel as in XXII, at 384 bits.
def reading(t, j):
    if j == 0:
        return R(1), R(0)
    a = (3 * t * j / 4).sqrt()
    ci = a.Ci()
    si = a.Si() - R.pi() / 2
    sn, cs = a.sin(), a.cos()
    f = (cs * ci + sn * si - a.log() - R.euler_constant()).exp()
    return f, f * (cs * si - sn * ci) * a / (2 * t)


R = RealBallField(384)
S = 10**54


def enc(x):
    return [int((x * S).lower().floor()), int((x * S).upper().ceil())]


@lru_cache(None)
def kernel(t):
    return R(1) if not t else reading(R(t.numerator) / int(t.denominator), 1)[0]


def candidates():
    yield "old", 0, [Q(28381 * i, 1000) for i in range(7)]
    for h in range(-16, 9):
        u = Q(2) ** h
        yield "linear", h, [i * u for i in range(7)]
        yield "reciprocal", h, [Q(0)] + [u / (7 - i) for i in range(1, 7)]
        for a in (2, 4, 16):
            yield "times" + str(a), h, [Q(0)] + [u * a**i for i in range(6)]


def norm(mat):
    return max(sum(abs(v) for v in row) for row in mat)


def encode(mat):
    return [[enc(x) for x in row] for row in mat]


def certify(bg, hists, alts):
    trial = []
    matrices = []
    J = matrix(R, 7, 7, lambda i, j: int(i >= j))
    for name, h, ts in candidates():

        def row(t):
            return [
                sum(c * kernel(t * (j + d)) for d, c in enumerate(bg) if c) / sum(bg)
                for j in range(7)
            ]

        K = matrix(R, [row(t) for t in ts])
        A = K.inverse()
        T = J * A
        gain = norm(T)
        residual = norm(T * K - J)
        assert residual < R(10) ** -45
        trial.append([name, h, enc(gain), enc(norm(K) * norm(A)), enc(residual)])
        matrices.append((K, T, ts))
    pick = min(range(len(trial)), key=lambda i: trial[i][2][1])
    top = trial[pick][2][1]
    assert all(r[2][0] > top for i, r in enumerate(trial) if i != pick)
    places = next(j for j in range(55) if 10**j * S > 2 * top)
    K, T, ts = matrices[pick]
    distances = []
    for delta in alts:
        y = [sum(z * r for z, r in zip(row, delta)) for row in K]
        distances.append(enc(max(map(abs, y)) / 2))
    closest = min(range(len(distances)), key=lambda i: distances[i][1])
    return dict(
        trial=trial,
        pick=pick,
        places=places,
        K=encode(K),
        T=encode(T),
        times=list(map(str, ts)),
        closest=closest,
        noise=distances,
    )


bg, hists, alts = json.load(sys.stdin)
print(json.dumps([certify(q, hists, alts) for q in [[1], bg]]))
