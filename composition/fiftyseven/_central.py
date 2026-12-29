"""One marked side with a signed unit or zero reading on the first pair."""

from itertools import combinations

from ._magnitudes import scalar_test
from ._oneaxis import orbits
from ._singlecell import Exceptions, c, layouts, sign
from .rings import prepare


def candidates():
    for k in (2, 3):
        for A in layouts(k):
            yield "unit", A, 1, c
    for A in orbits(3):
        for s, t in ((0, c), (c, 0)):
            yield "zero", A, s, t


def project(data, Y, nz):
    V, F, g = data
    if not scalar_test(Y, V, F, g, nz):
        return
    l, r = Y
    for a, b in [(w[l], w[r]) for w in F] + [(v[r], -v[l]) for v in V]:
        if nz(a) or nz(b):
            d = g[l] * a + g[r] * b
            assert nz(d)
            return a * g[0], b * g[0], d
    return ()


def second(Y, s, t, q, nz):
    if not q:
        return "free"
    a, b, d = q
    # In span eight, any nonzero noncentral pair was excluded independently.
    if (
        Y[0] ^ Y[1] == 3
        and not nz((a + b) ** 2 - s * s * d * d)
        and not nz((a - b) ** 2 - t * t * d * d)
    ):
        return
    if not nz(a + b) or not nz(a - b):
        return "zero"
    if not all(nz(x) for x in (a + b - d, a + b + d, a - b - d, a - b + d)):
        return "unit"


def align(A, s, t, Y, q, nz):
    """Force an additional row from either of the two supplied readings."""
    if not q:
        return [()]
    a, b, d = q
    R = (s, -t, t, -s) * 4
    S = [a * sign(x, Y[0]) + b * sign(x, Y[1]) for x in range(16)]

    def forced(x, z):
        for f, h in ((R, 1), (S, d)):
            a, b = h - f[x], h - f[z]
            if nz(a) or nz(b):
                if not (nz(a) and nz(b) and nz(a - b)):
                    return None
                return -b, a
        return ()

    def lift(x, z):
        p = forced(x, z)
        if p is None:
            return
        if not p:
            return []
        a, b = p
        if nz(a * (R[x] - 1) + b * (R[z] - 1)) or nz(a * (S[x] - d) + b * (S[z] - d)):
            return
        g = a + b
        contrast1 = (
            b * (sign(x, 1) * (s - t) - sign(x, 2) * (s + t))
            - a * (sign(z, 1) * (s - t) - sign(z, 2) * (s + t))
        ) * d
        contrast2 = (
            b * (sign(x, Y[0]) * q[1] - sign(x, Y[1]) * q[0])
            - a * (sign(z, Y[0]) * q[1] - sign(z, Y[1]) * q[0])
        ) * 2
        return a, b, g, contrast1, contrast2

    P = [lift(*e) for e in A]
    assert all(P)

    def good(pair, old):
        w = lift(*pair)
        if w is None:
            return False
        if not w:
            return True
        a, b, _, u, v = w
        for (x, z), p in old:
            if not p:
                continue
            r, t, _, m, n = p
            if nz(u * n - v * m):
                return False
            if x ^ z == pair[0] ^ pair[1] and (
                not nz(a * t - b * r) or not nz(a * r - b * t)
            ):
                return False
        return True

    E = list(zip(A, P, strict=True))
    for k in range(len(A)):
        if not good(A[k], E[:k]):
            return []
    choices = []
    used = set(sum(A, ()))
    for e in combinations(sorted(set(range(16)) - used), 2):
        if not good(e, E):
            continue
        if len(A) == 3:
            choices.append((e,))
        else:
            assert len(A) == 2
            # This branch covers exactly two transverse pairs.
            if any(x & 3 for x in e) or e[0] != 0:
                continue
            f = tuple(sorted({0, 4, 8, 12} - set(e)))
            if good(f, E + [(e, lift(*e))]):
                choices.append((e, f))
    return choices


def check(kind, A, s, t, nz):
    if kind == "zero" and not all(nz(x) for x in (s - 1, s + 1, t - 1, t + 1)):
        return []
    data = prepare(A, s, t, 1, nz)
    if not data:
        return []
    entries = []
    for Y in combinations(range(3, 16), 2):
        q = project(data, Y, nz)
        if q is None:
            continue
        v = second(Y, s, t, q, nz)
        if v:
            L = align(A, s, t, Y, q, nz)
            if L:
                entries.append((Y, v, L))
    return entries


def inspect(kind, A, s, t):
    e = Exceptions()
    ordinary = check(kind, A, s, t, e)
    exceptional = []
    for x in sorted(e.special):
        values = check(kind, A, x if s == c else s, x if t == c else t, bool)
        if values:
            exceptional.append((x, values))
    return ordinary, exceptional, len(e.special)
