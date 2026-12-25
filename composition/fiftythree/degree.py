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


def rows(d):
    words = {i: w for i, w in READINGS.items() if len(w) > d}
    letters = sorted(set("".join(words.values())))
    # Graded lex. Make n, p, t precede a and l wherever present.
    keys = sorted(letters, key=lambda x: (x not in "npt", x))
    by_name = dict(zip("abcdefghijklmnopqrstuvwxyz", jd.INPUTS, strict=True))
    axes = tuple(by_name[x] for x in keys)
    for i, w in words.items():
        f = jd.ORIGINAL[i - 1].xreplace(
            {x: 0 for x in jd.INPUTS if x not in axes and x != jd.k}
        )
        term = sp.Poly(f, *axes).monoms(order="grlex")[0]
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


def obstruction(d, h, max_gate):
    letters, V = rows(d)
    faces = list(cones(V, START[d]))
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

    possible = [
        w
        for length in range(2, d * max_gate + 1)
        for w in visit("", 0, length, [0] * len(norm))
    ]
    assert counts.total() == comb(n + d * max_gate, n) - n - 1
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


def run(times, inputs):
    jd.check_obstructions()
    pilot = [jd.verify(d) for d in jd.COUNTS]
    for r in (0, 1, 17):
        jd.check_incidence(r)
        jd.verify(8, r)
    return {
        "pilot": pilot,
        "projection": finite_projection(),
        "obstructions": [obstruction(2, 8, 6), obstruction(3, 3, 3)],
    }
