"""Leading exponent certificates for triangular polynomial lifts of signed readings."""

from collections import Counter
from fractions import Fraction as Q
from math import comb

import sympy as sp

from .. import jones_degree as jd

READINGS = {
    5: "aaeeee",
    6: "aayy",
    7: "aarryyyy",
    9: "aall",
    11: "dduuuuuuuuyy",
    12: "bnn",
    13: "pps",
    14: "ppt",
}
START = {2: (0, 1, 2, 6, 7, 12, 14, 15, 16, 17, 18, 19), 3: (1, 2, 3, 4, 7, 9, 11)}


CORE_START = {2: (0, 1, 5, 6, 10, 12, 13, 15, 16, 17), 3: (0, 4, 6, 8, 9, 10)}


def rows(d, core=False):
    items = READINGS.copy()
    if core:
        items.pop(11)
        items[11] = "aann"
    words = {i: w for i, w in items.items() if len(w) > d}
    letters = sorted(set("".join(words.values())))
    # Graded lex. Make n, p, t precede a and l wherever present.
    keys = sorted(letters, key=lambda x: (x not in "npt", x))
    if core and d == 2:
        keys = ["p", *(x for x in keys if x != "p")]
    by_name = dict(zip("abcdefghijklmnopqrstuvwxyz", jd.INPUTS, strict=True))
    axes = tuple(by_name[x] for x in keys)
    for i, w in words.items():
        f = jd.ORIGINAL[i - 1].xreplace(
            {x: 0 for x in jd.INPUTS if x not in axes and x != jd.k}
        )
        # Subtract freely available input terms of degree <= d first.
        term = next(
            v
            for v in sp.Poly(f, *axes).monoms(
                order="lex" if core and d == 2 else "grlex"
            )
            if sum(v) > d
        )
        assert term == tuple(w.count(s) for s in keys)
    vectors = [
        [w.count(c) for c in letters]
        for w in [*(c * d for c in letters), *words.values()]
    ]
    return letters, sp.Matrix(vectors)


def cones(V, start):
    """Walk the facets with right sides 1 + eps^(row+1), exactly."""
    n = V.cols
    R = V.rows

    def terms(b):
        return [sp.Rational(0)] * (R + 1)

    def sign(t):
        return next((v for v in t if v), 0)

    q = [start]
    seen = {start}
    for b in q:
        B = V[list(b), :]
        det = abs(int(B.det(method="domain-ge")))
        assert det
        M = B.inv()
        T = V * M
        assert T[list(b), :] == sp.eye(n)
        assert all(t.q and det % int(t.q) == 0 for t in M)
        slacks = {}
        for i in range(R):
            if i in b:
                continue
            t = terms(b)
            t[0] = 1 - sum(T[i, :])
            t[i + 1] = 1
            for j, z in enumerate(b):
                t[z + 1] = -T[i, j]
            assert sign(t) > 0
            slacks[i] = t
        yield [b, det, [int(det * sum(M[j, :])) for j in range(n)]]
        for j in range(n):
            # Decrease the j-th active value. The next tight inequality
            # is the lexicographically least positive ratio.
            choices = [
                (tuple(v / (-T[i, j]) for v in t), i)
                for i, t in slacks.items()
                if T[i, j] < 0
            ]
            if choices:
                _, i = min(choices)
                a = tuple(sorted((*b[:j], *b[j + 1 :], i)))
                if a not in seen:
                    q.append(a)
                    seen.add(a)


def obstruction(d, h, max_gate=None):
    core = max_gate is None
    letters, V = rows(d, core)
    faces = list(cones(V, (CORE_START if core else START)[d]))
    n = len(letters)
    den = d**n
    base = sum(r[1] for r in faces)
    assert d ** (h - 1) * den < base <= d**h * den
    # Extra point d*v. Exact integer lower bound on enlarged volume.
    norm = [b for _, _, b in faces]
    weights = [w for _, w, _ in faces]
    least = [[min(r[i:]) for i in range(n)] for r in norm]
    bound = den * d**h
    counts = Counter()

    def visit(word, first, remain, dots):
        if not remain:
            counts["pass"] += 1
            yield word
            return
        for j in range(first, n):
            v = [a + d * b[j] for a, b in zip(dots, norm, strict=True)]
            score = sum(
                max(w, t + d * (remain - 1) * b[j])
                for w, t, b in zip(weights, v, least, strict=True)
            )
            if score <= bound:
                yield from visit(word + letters[j], j, remain - 1, v)
            else:
                counts["cut"] += comb(n - j + remain - 2, remain - 1)

    cap = d**h if core else d * max_gate
    prefix = "p" if core and d == 2 else ""
    init = [d * t[letters.index("p")] if prefix else 0 for t in norm]
    possible = [
        w
        for length in range(2, cap + 1)
        for w in visit(prefix, 0, length - len(prefix), init)
    ]
    assert counts.total() == sum(
        comb(n + m - 1, n - 1) for m in range(2 - len(prefix), cap + 1 - len(prefix))
    )
    if core:
        if d == 2:
            assert not possible
        else:
            assert max(map(len, possible)) == 3
    else:
        assert max(map(len, possible)) == max_gate
        if d == 2:
            assert len(possible) < h
        else:
            assert d * max_gate < 12
    return {
        "degree": d,
        "h": h,
        "letters": letters,
        "points": [list(map(int, r)) for r in V.tolist()],
        "volume": str(Q(base, den)),
        "cones": faces,
        "checked": counts.total(),
        "allowed": possible,
    }


def finite_projection():
    """Check the six-input slice and growth bounds in the degree-five proof."""
    a, e, r, d, u, y = jd.a, jd.e, jd.r, jd.d, jd.u, jd.y
    A, B, C = sp.symbols("alpha gamma delta")
    keep = {a, e, r, d, u, y}
    sub = {x: 0 for x in jd.INPUTS if x not in keep} | {e: a + A, d: y + B, u: y + C}
    q5, q7, q11 = (jd.ORIGINAL[i - 1].xreplace(sub) for i in [5, 7, 11])
    assert sp.Poly(q5 - a**6, a, y).total_degree() < 6
    assert sp.Poly(q11 - 16 * y**12, a, y).total_degree() < 12
    assert q7 == 16 * r**2 * y**4 * (a**2 - 1) + 1 - (y + C) ** 2
    assert (
        sp.expand(
            q11
            - 1
            - 16
            * (y + B) ** 2
            * y**2
            * ((a + (y + C) ** 4 - a * (y + C) ** 2) ** 2 - 1)
        )
        == 0
    )
    # In the small-y case d,u grow linearly. Otherwise y,r grow linearly.
    # Record exponents for y and a^2-1 in the two cases.
    s = 5
    cases = [(Q(s - 2 - 8, 2), 2), (1, s - 2 - 4)]
    powers = next(
        (h, j)
        for h in range(1, 10)
        for j in range(1, 20)
        if all(h * b + j * c < 0 for b, c in cases)
    )
    assert powers == (5, 6)
    return {
        "budget": s,
        "base": ["e-a", "r", "d-y", "u-y"],
        "equations": [str(q) for q in (q5, q7, q11)],
        "module_spans": [6, 12],
        "product": list(powers),
        "growth": [
            [str(b), str(c), str(powers[0] * b + powers[1] * c)] for b, c in cases
        ],
    }


def elimination():
    """Enumerate possible dominant monomials for the two-scale projection."""
    # theta is the excess exponent in reading 11. For j>=1 we have
    # theta=1-j*(1-nu) and sigma=-2/k+theta/2. Test ties exactly.
    data = []
    for k in (1, 2):
        N = 11 - 4 // k
        M = 6 - k
        assert M - 6 + k == 0
        assert N - 1 == 10 - 4 // k
        for j in (1, 2, 3):
            lower = 1 - Q(1, j)
            upper = Q(3, 4)
            assert lower < upper
            tilts = {}
            for q in range(6):
                for i in range(6 - q):
                    for s in range(6 - i - q):
                        a = Q(q) + s * (Q(1 - j, 2) - Q(2, k))
                        b = Q(i) + s * Q(j, 2)
                        tilts[q, i, s] = a, b
            links, ties = [], []
            for (q, i, s), (a, b) in tilts.items():
                assert (a, b) != (2, 4)
                if b != 4:
                    nu = (a - 2) / (4 - b)
                    if lower < nu <= upper:
                        assert (4 - i) > j * (1 + s)
                        price = q - (4 - i) * (1 + Q(10 - N, j))
                        assert price < 0
                        links.append([[q, i, s], str(nu), str(price)])
                for other, (c, d) in tilts.items():
                    if other <= (q, i, s):
                        continue
                    if d == b:
                        if a == c:
                            assert max(a - 2 + (b - 4) * v for v in [lower, upper]) <= 0
                        continue
                    t = (a - c) / (d - b)
                    if lower < t <= upper:
                        assert a + b * t <= 2 + 4 * t
                        if a + b * t == 2 + 4 * t:
                            ties.append([[q, i, s], list(other), str(t)])
            data.append(
                {
                    "degrees": [5, M, N],
                    "k": k,
                    "j": j,
                    "terms": len(tilts),
                    "balances": links,
                    "ties": ties,
                }
            )
    return data


def overlap():
    """Nonlinear coefficient rows on two transverse Jones slices."""
    from itertools import product

    from .atlas import cubic, quadratic, quartic

    u, d, y = jd.u, jd.d, jd.y
    zero = {x: 0 for x in jd.INPUTS}
    A = {**zero, u: u, d: d, y: u + d}
    B = {**zero, **{x: x for x in jd.INPUTS if str(x) in "abelnprsty"}}
    g = jd.ORIGINAL[10].xreplace(A)
    assert sp.expand(g - 1 - 16 * d**2 * (u + d) ** 2 * (u**8 - 1)) == 0
    assert jd.ORIGINAL[10].xreplace(B) == (jd.a**2 - 1) * jd.n**2 + 1

    def restrict(gates, sub):
        p = sub.copy()
        for v, f in gates.items():
            p[v] = sp.expand(f.xreplace(p))
        reads = [sp.Poly(p[s], *jd.INPUTS) for s in gates]
        terms = {t for f in reads for t in f.monoms() if sum(t) > 1}
        return sp.Matrix([[f.coeff_monomial(t) for f in reads] for t in sorted(terms)])

    results = []
    for D, build in [(2, quadratic), (3, cubic), (4, quartic)]:
        gates, _ = build()
        a, b = restrict(gates, A), restrict(gates, B)
        joint = a.col_join(b)
        common = int(a.rank() + b.rank() - joint.rank())
        bases = []
        for t in a.T.row_join(-b.T).nullspace():
            h = (a.T * t[: a.rows, :]).T
            if any(h):
                bases.append(h)
        H = sp.Matrix.vstack(*bases).rref()[0] if bases else sp.zeros(0, len(gates))
        assert H.rank() == common and all(v == int(v) for v in H)
        results.append(
            {
                "cap": D,
                "gates": list(map(str, gates)),
                "ranks": [int(Y.rank()) for Y in (a, b, joint)],
                "common": [list(map(int, H[i, :])) for i in range(common)],
            }
        )

    def degrees(costs, cap):
        return sorted(
            {
                sum(x * c for c, x in zip(costs, p, strict=True)) + n
                for p in product(range(cap + 1), repeat=len(costs))
                for n in range(cap + 1 - sum(p))
            }
        )

    cases = []
    for f in [2, 3]:
        for h in degrees([f], 3):
            if h < 4:
                continue
            large = [
                (i, j, m, i * h + j * f + m)
                for i, j, m in product(range(4), repeat=3)
                if i + j + m <= 3 and i * h + j * f + m >= 12
            ]
            assert all(
                sum(a[-1] == w for a in large) <= 1
                for w in {x[-1] for x in large}
                if w > 12
            )
            cases.append([f, h, large])
    return {"tail": str(g), "cubic": cases, "ranks": results}


def shift_price(bound, real=False, constant=False):
    """Integer price of an affine shift per T, with or without the U*T input."""
    from math import isqrt

    if type(bound) is not int or bound < 0:
        raise ValueError("use a nonnegative integral bound")
    if real:
        if constant:
            # ceil(B^2/4 - B)
            return max(0, (bound * bound + 3) // 4 - bound)
        return max(0, bound + 2 - isqrt(4 * (2 * bound + 1)))
    center = bound // 2 if constant else isqrt(2 * bound + 1) - 1
    z = isqrt(center)
    return max(
        0,
        *(
            -((u**4 - bound * (u**2 - 1)) // (1 if constant else 1 + u**2))
            for u in [z, z + 1]
        ),
    )


def sign_cost():
    """Exact 12-fixed comparison and bounded-domain price with V also fixed."""
    from .atlas import quadratic

    g, reads = quadratic()
    _, _, U, T, _, _, _, _, _, V, W, H, J, _, _ = g
    a, n, u = jd.a, jd.n, jd.u
    D = a + u**4 - a * u**2
    fixed = {v: f for v, f in g.items() if v not in (V, W, H)}
    sub = {x: 0 for x in jd.INPUTS if x not in (a, n, u)}
    for v, eq in fixed.items():
        sub[v] = eq.xreplace(sub)
    assert {sub[v] for v in fixed} == {0, a**2, u**2, n}
    assert sp.expand(jd.ORIGINAL[10].xreplace(sub) - 1 - n**2 * (D**2 - 1)) == 0
    lam, mu = sp.symbols("lambda mu")
    new = {**fixed, V: U * T, W: a * T + (U - a) * V + lam * T + mu * V}
    shifted = list(reads)
    shifted[10] = (W - lam * T - mu * V) ** 2 - T**2 + 1 - (jd.x + J) ** 2
    expanded = {}
    for symbol, expr in new.items():
        assert expr.free_symbols <= set(jd.INPUTS) | expanded.keys() | {lam, mu}
        expanded[symbol] = expr.xreplace(expanded)
    assert sp.expand(expanded[W] - (D + lam + mu * u**2) * jd.T0) == 0
    assert all(
        sp.expand(f.xreplace(expanded) - q) == 0
        for f, q in zip(shifted, jd.ORIGINAL, strict=True)
    )
    eqs = [s - expr for s, expr in new.items()] + shifted
    axes = (set(jd.INPUTS) | new.keys()) - {jd.k}
    assert len(new) == 14 and len(eqs) == 28
    assert (
        max(sp.Poly(expr, *sorted(axes, key=str)).total_degree() for expr in eqs) == 2
    )

    # A possible additional slope term has form alpha*u^2 + beta*a + gamma*u + eta.
    c, h, k, m = sp.symbols("c h k m")
    adj = c * u**2 + h * a + k * u + m
    for sign, value in [(1, 2 * u**2), (-1, 0)]:
        assert sp.Poly((sign * D + adj).subs(a, value), u).LT() == ((4,), -1)
    grid = []
    for bound in [*range(33), 100, 256, 1000, 10**6, 2**256]:
        row = [bound]
        for constant in [False, True]:
            s = shift_price(bound, constant=constant)
            t = shift_price(bound, real=True, constant=constant)
            assert 0 <= s <= t
            row.extend([s, t])
        grid.append(row)
    return {
        "fixed": [str(v) for v in fixed],
        "slice": [str(sub[v]) for v in fixed],
        "new": [str(new[v]) for v in (V, W)],
        "readout": str(shifted[10]),
        "columns": [
            "bound",
            "both_integral",
            "both_real",
            "constant_integral",
            "constant_real",
        ],
        "grid": grid,
    }


def run(times, inputs):
    jd.check_obstructions()
    pilot = [jd.verify(d) for d in jd.COUNTS]
    for r in (0, 1, 17):
        jd.check_incidence(r)
        jd.verify(8, r)
    return {
        "pilot": pilot,
        "projection": finite_projection(),
        "overlap": overlap(),
        "elimination": elimination(),
        "sign_cost": sign_cost(),
        "core": [obstruction(2, 6), obstruction(3, 2)],
        "obstructions": [obstruction(2, 8, 6), obstruction(3, 3, 3)],
    }
