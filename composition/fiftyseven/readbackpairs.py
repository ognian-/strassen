"""Require simultaneous readings on the last internal pure pair."""

from itertools import combinations

from ..fortyseven.common import get
from ._central import project, second
from ._singlecell import Exceptions, c, sign
from .rings import prepare

REQUIRES = ("lastaxis",)


def allowed(A, t, nz):
    data = prepare(A, 1, t, 1, nz)
    if not data:
        return []
    options = []
    for Y in combinations(range(3, 16), 2):
        q = project(data, Y, nz)
        if q is None or not second(Y, 1, t, q, nz):
            continue
        options.append((Y, q))
    return options


def response(L, q, x):
    return q[0] * sign(x, L[0]) + q[1] * sign(x, L[1]) - q[2]


def complement(L, q, x):
    return q[1] * sign(x, L[0]) - q[0] * sign(x, L[1])


def planes(A, L):
    Y0 = (1, 2)
    q0 = L[0][1]
    T = {}
    for x, z in A:
        a, b = response(Y0, q0, z), -response(Y0, q0, x)
        T[x, z] = (
            a,
            b,
            [b * complement(Y, q, x) - a * complement(Y, q, z) for Y, q in L],
        )
    return T


def fits(A, B, T, L, nz):
    x, z = B
    tests = [(response(Y, q, x), response(Y, q, z)) for Y, q in L[1:]]
    vals = [(-complement(Y, q, z), complement(Y, q, x)) for Y, q in L]
    for a, b, C in T.values():
        for i, j in combinations(range(3), 2):
            tests.append(
                tuple(
                    C[i] * v - C[j] * u for u, v in zip(vals[i], vals[j], strict=True)
                )
            )
    p = next(((b, -a) for a, b in tests if nz(a) or nz(b)), None)
    if p is None:
        return ()
    a, b = p
    if not nz(a) or not nz(b) or not nz(a + b):
        return
    if any(nz(i * a + j * b) for i, j in tests):
        return
    for (r, w), (g, h, _) in T.items():
        if x ^ z == r ^ w and (not nz(a * h - b * g) or not nz(a * g - b * h)):
            return
    return a, b


def check(A, t, nz, extend=None):
    good = []
    for (Y, q), (Z, r) in combinations(allowed(A, t, nz), 2):
        if not set(Y).isdisjoint(Z):
            continue
        assert q and r
        a, b, d = q
        x, y, h = r
        if (
            Y[0] ^ Y[1] == Z[0] ^ Z[1]
            and not nz(((a + b) * h) ** 2 - ((x + y) * d) ** 2)
            and not nz(((a - b) * h) ** 2 - ((x - y) * d) ** 2)
        ):
            continue
        L = [((1, 2), (1 + t, 1 - t, 2)), (Y, q), (Z, r)]
        T = planes(A, L)
        for B in combinations((0, 4, 8, 12), 2):
            v = fits(A, B, T, L, nz)
            if v is not None:
                if extend:
                    w = extend(B, v, T, L, nz)
                    if w:
                        good.append((Y, Z, B, w))
                else:
                    good.append((Y, Z, B, "forced" if v else "free"))
    return good


def run(times, inputs):
    result = []
    for r in get("lastaxis", inputs):
        if not r["generic"] and not r["points"]:
            continue
        A = r["A"]
        assert len(A) == 2 and r["kind"] == "unit"
        e = Exceptions()
        family = check(A, c, e)
        points = []
        for x in sorted(e.special):
            u = check(A, x, bool)
            if u:
                points.append((x, u))
        result.append(
            {"A": A, "generic": family, "checked": sorted(e.special), "points": points}
        )
    return result
