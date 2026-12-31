"""Real branches on the live one-dimensional signed grids."""

from functools import cache
from itertools import combinations
from math import prod

from sympy import ZZ
from sympy.polys.fields import field
from sympy.polys.rings import ring

from ..fiftyeight.calibrations_lifts import factors
from ..fiftyseven._magnitudes import scalar_test, signed_panels
from ..fiftyseven._singlecell import sign
from .projective import LETTERS, project

K, t = field("t", ZZ)
R = K.ring


@cache
def variables(d):
    return ring(",".join(LETTERS[:d]), ZZ)[0]


def basis(d, text):
    S = variables(d)
    return [S.from_expr(q.replace("^", "**")) for q in text.split(",")]


def impossible(G):
    for p in G:
        if not p:
            continue
        if (
            all(all(k % 2 == 0 for k in m) for m in p)
            and len({v > 0 for v in p.values()}) == 1
        ):
            return "definite", str(p)
        ids = {j for m in p for j, k in enumerate(m) if k}
        if len(ids) == 1:
            j = next(iter(ids))
            f = R.from_dict({(m[j],): v for m, v in p.items()})
            if (
                len(f) == 3
                and f.degree() == 2
                and abs(f.get((1,), 0)) == 1
                and f[(2,)] * f[(0,)] == -1
            ):
                return "golden", str(p)
    return None


def value(poly, x):
    return sum(
        int(a) * prod(x[j] ** k for j, k in enumerate(m) if k) for m, a in poly.items()
    )


@cache
def real(x):
    return int(x.as_expr().as_poly().count_roots())


def sub(G, d):
    for seed in range(d):
        known = {seed: t}
        steps = []
        while len(known) < d:
            direct = False
            for index, P in enumerate(G):
                unknown = {
                    j for m in P for j, e in enumerate(m) if e and j not in known
                }
                if len(unknown) != 1:
                    continue
                j = next(iter(unknown))
                if any(m[j] > 1 for m in P):
                    continue
                c = K(value(P, {**known, j: K.zero}))
                b = K(value(P, {**known, j: K.one})) - c
                if not b or any(
                    real(x) and x != R.gens[0] for x in factors(b.numer.gcd(c.numer))
                ):
                    continue
                known[j] = -c / b
                steps.append([j, index])
                direct = True
                break
            if not direct:
                break
        if len(known) == d:
            assert all(not value(p, known) for p in G)
            return seed, [known[k] for k in range(d)], steps
    raise AssertionError(str(G))


def remove_common(W):
    a = next(x for v in W for x in v if x)
    for v in W:
        for x in v:
            a = a.gcd(x)
    return [[x.exquo(a) for x in v] for v in W]


def normalized(T, S):
    pairs, unit, d = project(T)
    assert d == len(S)
    V = []
    for row in unit:
        j = next(k for a, k in row if k)
        root = S[j - 1]
        V.append([a * (root.numer if k else root.denom) for a, k in row])
    X = range(4)
    Y = range(4, 8)

    def cell(i, j, Z):
        return sum(
            a * b * sign(x, y)
            for a, x in zip(Z[i], pairs[i], strict=True)
            for b, y in zip(Z[j], pairs[j], strict=True)
        )

    P = {(i, j): cell(i, j, V) for i in X for j in Y}
    assert all(P.values()) and all(z for v in V for z in v)
    W = []
    for A, f in [(X, lambda k: P[k, 4]), (Y, lambda k: P[0, k])]:
        W.extend(
            remove_common(
                [[a * prod(f(k) for k in A if k != i) for a in V[i]] for i in A]
            )
        )
    P = {(i, j): cell(i, j, W) for i in X for j in Y}
    assert len(set(P.values())) == 1
    Z = [[b, -a] for a, b in W]
    Q = {(i, j): cell(i, j, Z) for i, j in P}
    base = next(
        (i, j)
        for i, j in P
        if (pairs[i][0] ^ pairs[i][1]) & (pairs[j][0] ^ pairs[j][1])
        and sign(pairs[i][0] ^ pairs[i][1], pairs[j][0] ^ pairs[j][1]) < 0
    )
    a, b = base
    assert P[base] and Q[base]
    assert all(Q[i, j] * Q[base] == Q[i, b] * Q[a, j] for i, j in P)
    return [row[0] for row in T], W, base, P[base]


def sample(p, x):
    return sum(int(v) * x**j for (j,), v in p.items())


def test(w, W, anchor, nz):
    pairs = [divmod(t, 16) for t in w]
    for i, j in combinations(range(8), 2):
        a, b = pairs[i]
        c, d = pairs[j]
        if (i < 4) != (j < 4) or a ^ b != c ^ d:
            continue
        if any(
            not nz(W[i][0] - s * u) and not nz(W[i][1] - s * v)
            for s in (-1, 1)
            for u, v in [W[j], W[j][::-1]]
        ):
            return "copy"
    outcome = []
    for side in range(2):
        ids = range(4, 8) if not side else range(4)
        free = sorted(
            set(range(16)) - {x for i in range(8) if i not in ids for x in pairs[i]}
        )
        V, F, G = signed_panels(ids, W, anchor if side else anchor[::-1], w)
        outcome.append(
            [
                Y
                for r in (2, 3)
                for Y in combinations(free, r)
                if scalar_test(Y, V, F, G, nz)
            ]
        )
    return outcome


def inspect(T, S):
    w, W, anchor, scale = normalized(T, S)
    special = set()

    def nz(p):
        if p and not isinstance(p, int):
            special.update(factors(p))
        return bool(p)

    generic = test(w, W, anchor, nz)
    trials = []
    for f in sorted(special, key=str):
        many = real(f)
        if not many:
            continue

        def at(p, f=f):
            return bool(p) and (isinstance(p, int) or f not in factors(p))

        if (
            not all(at(p.numer) and at(p.denom) for p in S)
            or not all(at(a * b) for a, b in W)
            or not at(scale)
        ):
            result = "forbidden"
        else:
            result = test(w, W, anchor, at)
        trials.append([str(f), many, result])
    return generic, trials, len(special) - len(trials)
