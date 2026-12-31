"""Return the Walsh weights to the remaining real scalar addresses."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from math import prod

from sympy import QQ, Symbol, groebner, solve_poly_system, sqrt

from ..fiftyeight.calibrations_lifts import domain, factors
from ..fiftyseven._magnitudes import equations, scalar_test, signed_panels
from ..fortyseven.common import past


def cases(five, lists):
    """Expand gauge classes again before returning to individual addresses."""
    for z in past(57, "voidcells")[1:]:
        for i, (k, w, d, _, _, status, *args) in enumerate(z["cases"]):
            if status != "empty":
                yield [k, z["n"], i], w, d, status
    links = past(58, "calibrations_classes")
    lifts = past(58, "calibrations_lifts")
    cells = past(58, "calibrations_cells")
    for (n, grp), (m, info), z in zip(links, lifts, cells, strict=True):
        assert n == m == z["rows"]
        for block, (a, b, kind, *rest) in zip(grp, info, strict=True):
            if kind not in {"irrational", "two steps"}:
                continue
            assert a == block[0] and b == len(block)
            for i in block:
                w, _, _, d = z["lists"][i]
                yield [4, n, i], w, d, kind
    for p, z in zip(five, lists, strict=True):
        for (i, c, kind, *data), (d, grp) in zip(
            p["classes"], z["classes"], strict=True
        ):
            if kind != "irrational":
                continue
            for j, w in enumerate(grp):
                yield [5, z["n"], i, j], w, d, kind


@cache
def field():
    return QQ.algebraic_field(sqrt(5))


def look(n, w, X, anchor, nz=bool):
    survey = []
    for side in range(2 if n == 4 else 1):
        chosen = range(n, 8) if not side else range(n)
        used = w[:n] if not side else w[n:]
        now = anchor[::-1] if not side else anchor
        V, F, G = signed_panels(chosen, X, now, w)
        left = sorted(set(range(16)) - {t for y in used for t in divmod(y, 16)})
        if n == 5:
            lines = defaultdict(list)
            for y in left:
                z = next((x[y] for x in F if x[y]), field().one)
                lines[tuple(x[y] / z for x in F)].append(y)
            groups = [a for k, a in lines.items() if any(k)]
            necessary = len(groups) <= 2 and all(len(g) > 1 for g in groups)
            survey.append([groups, necessary])
        else:
            good = []
            for l in (2, 3):
                for Y in combinations(left, l):
                    if scalar_test(Y, V, F, G, nz):
                        good.append(Y)
            survey.append(good)
    return survey


def solve(n, w, d):
    ring, *gens = domain(d)
    eq, avoid, forbid, weights, scale, anchor = equations(n, w, ring, gens)
    bad = frozenset(f for v in avoid for f in factors(v))
    order = sorted(
        {prod(factors(p) - bad, start=ring.one).as_expr() for p in eq if p}, key=str
    )
    h = Symbol("r")
    G = groebner(order, h, *ring.symbols, domain=QQ)
    for g in G:
        if len(g.free_symbols) == 1 and not g.as_poly().count_roots():
            return ["nonreal", str(g)]
    if not groebner(order, *ring.symbols, domain=QQ).is_zero_dimensional:
        order = order + [h * prod(bad, start=ring.one).as_expr() - 1]
        universe = (h, *ring.symbols)
    else:
        universe = ring.symbols
    if n == 5 and not groebner(order, *universe, domain=QQ).is_zero_dimensional:
        return collinear(n, w, weights, anchor, ring, order, bad)
    sols = solve_poly_system(order, *universe, strict=True)
    K = field()
    tested = []
    for row in sols or []:
        if any(x.is_real is False for x in row):
            tested.append([list(map(str, row)), "complex"])
            continue
        env = tuple(K.from_sympy(x) for x in row[-len(ring.symbols) :])

        def vl(p, env=env):
            ans = K.zero
            for t, coef in p.items():
                m = K.convert(int(coef))
                for q, e in zip(env, t, strict=True):
                    if e:
                        m *= q**e
                ans += m
            return ans

        v = list(map(str, row))
        if not all(vl(p) for p in avoid):
            tested.append([v, "zero"])
            continue
        assert not any(vl(p) for p in eq)
        if any(not vl(a) and not vl(b) for a, b in forbid):
            tested.append([v, "copy"])
            continue
        X = [tuple(map(vl, p)) for p in weights]
        result = look(n, w, X, anchor)
        live = result[0][1] if n == 5 else all(result)
        if live:
            assert n == 4 and all(len(p) == 1 for p in result)
            r = predicted(n, w, d, anchor, X, vl(scale), [p[0] for p in result])
            tested.append([v, *r, result])
        else:
            tested.append([v, "addresses", result])
    return ["finite", tested]


def generic(w):
    R, x = domain(2)
    eq, avoid, _, weights, _, anchor = equations(4, w, R, [x])
    assert not any(eq)
    special = set()

    def nz(p):
        if p and not isinstance(p, int):
            special.update(factors(p))
        return bool(p)

    g = look(4, w, weights, anchor, nz)
    return g, sorted(special, key=str), weights, avoid, anchor


def predicted(n, w, d, anchor, X, scale, new):
    from ..fiftyseven._singlecell import sign

    assert n == 4 and all(len(Y) == 2 for Y in new)
    K = field()
    ext = []
    for i, Y in enumerate(new):
        other = range(4) if i else range(4, 8)
        V, F, G = signed_panels(other, X, anchor if i else anchor[::-1], w)
        q = next(([f[t] for t in Y] for f in F if any(f[t] for t in Y)), None)
        if q is None:
            a, b = Y
            q = next(([v[b], -v[a]] for v in V if v[b] or v[a]), None)
        assert q and all(q)
        c = 4 * scale / sum(t * G[y] for t, y in zip(q, Y, strict=True))
        ext.append([t * c for t in q])

    def pair(x, z, r, s):
        return sum(
            a * b * sign(i, j)
            for i, a in zip(x, r, strict=True)
            for j, b in zip(z, s, strict=True)
        )

    target = 4 * scale
    x, y = new
    a, b = ext

    def norm(v):
        return str(K.to_sympy(v / target).expand())

    value = pair(x, y, a, b)
    if value != target:
        return ["direct", norm(value)]
    E = [divmod(t, 16) for t in w] + [x, y]
    data = X + ext

    def U(i, j):
        a, b = data[i]
        c, d = data[j]
        return pair(E[i], E[j], [b, -a], [d, -c])

    u, v = anchor
    if U(8, 9) * U(u, v) != U(8, v) * U(u, 9):
        return ["pivot", norm(U(8, 9))]
    return ["accepted", new]


def collinear(n, w, weights, anchor, ring, order, bad):
    # The six remaining row addresses must lie on at most two lines
    # after taking the two independent corrected column readings.
    _, F, _ = signed_panels(range(n, 8), weights, anchor[::-1], w)
    left = sorted(set(range(16)) - {t for y in w[:n] for t in divmod(y, 16)})
    h = Symbol("r")
    G = groebner(
        order + [h * prod(bad, start=ring.one).as_expr() - 1],
        h,
        *ring.symbols,
        domain=QQ,
    )
    tests = []
    for a in combinations(left, 3):
        p = prod(F[0][x] * F[1][y] - F[1][x] * F[0][y] for x, y in combinations(a, 2))
        if not p:
            continue
        r = prod(factors(p) - bad, start=ring.one).as_expr()
        v = G.reduce(r)[1]
        if v:
            tests.append((a, v))
            if list(groebner(list(G) + [v], h, *ring.symbols, domain=QQ)) == [1]:
                return ["lines", a, str(v)]
    assert list(
        groebner(list(G) + [v for a, v in tests], h, *ring.symbols, domain=QQ)
    ) == [1]
    return ["combined", [(a, str(v)) for a, v in tests]]


def ratios(w):
    result, primes, X, avoid, anchor = generic(w)
    assert result == [[], []]
    evidence = []
    for f in primes:

        def nz(v, f=f):
            if isinstance(v, int):
                return bool(v)
            return bool(v) and f not in factors(v)

        if not all(map(nz, avoid)):
            test = ["zero"]
        elif not f.as_expr().as_poly().count_roots():
            test = ["complex"]
        else:
            test = look(4, w, X, anchor, nz)
        evidence.append((str(f), test))
    return ["family", evidence]
