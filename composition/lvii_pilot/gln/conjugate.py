"""Global Hecke character experiments, with conjugation enforced on the inputs."""

from collections import Counter
from hashlib import sha256
from itertools import product
from math import isqrt

from .global_twists import AXES, gm, gp
from .thin import cofactors

ZERO = (0,) * 11


def var(i):
    return ZERO[:i] + (1,) + ZERO[i + 1 :]


X, Y, Z, W, L, R, A, H, D, E, O = map(var, range(11))
PHASES = ((ZERO, ZERO), (X, Y), (Z, W))


class Words:
    """Four Laurent variables, their two products of base twists and five torsion coordinates."""

    def __init__(self, d):
        self.d = d

    def add(self, *keys):
        t = tuple(map(sum, zip(*keys, strict=True)))
        return t[:6] + (
            t[6] % self.d,
            t[7] % self.d,
            t[8] % 2,
            t[9] % 2,
            t[10] % self.d,
        )

    def power(self, key, e):
        return self.add(tuple(e * t for t in key))

    def sigma(self, g):
        x, y, z, w, l, r, a, h, d, e, o = g
        return self.add((l - x, r - y, l - z, r - w, l, r, a, a - h, d, e + d, o))

    def twist(self, U, *keys):
        h = self.add(*keys)
        return [self.add(t, h) for t in U]

    def rows(self, a, b):
        for t in a + b:
            assert self.sigma(self.sigma(t)) == t
        p = (a, list(map(self.sigma, a)))
        q = (b, list(map(self.sigma, b)))
        return tuple(
            sorted(self.add(x, y) for x in p[i] for y in q[j]) for i, j in AXES
        )

    def observe(self, v, s, t):
        shifts = (ZERO, s, t, self.add(s, t))
        return sorted(
            self.add(g, h) for seq, g in zip(v, shifts, strict=True) for h in seq
        )

    def compare(self, inputs):
        v, w = (self.rows(a, b) for a, b in inputs)
        assert v != w
        assert all(self.observe(v, s, t) == self.observe(w, s, t) for s, t in PHASES)
        return v, w

    def arc(self, n, dual, before):
        # The base character on one side determines its entire second label.
        b = R if dual else L
        vals = []
        for i, pair in enumerate(PHASES):
            h = self.add(b, pair[dual])
            h = self.sigma(h)  # b times all ratios except i
            k, j = (i + 1) % 3, (i + 2) % 3
            for u in range((j - k) % n):
                m = k + u + (0 if before else i)
                vals.append(self.add(h, self.power(O, -m if dual else m)))
        assert len(vals) == n
        return vals

    def blocks(self, n, dual, before):
        z = self.power(O, -1 if dual else 1)
        w = self.power(z, 2)
        assert n >= 6 and self.d == 3
        coeff = [
            [w],
            [z, E] if before else [self.add(E, z), ZERO],
            [ZERO, self.add(E, z), self.add(E, w)]
            if before
            else [z, E, self.add(E, w)],
        ]
        if n % 2:
            coeff[0] = [E, self.add(E, z)]
        coeff[0] += [ZERO, E] * ((n - 6) // 2)
        v = []
        for i, pair in enumerate(PHASES):
            v += self.twist(
                coeff[i], self.sigma(self.add(R if dual else L, pair[dual]))
            )
        assert len(v) == n
        return v

    def minors(self, direction, b, model):
        # Build P_0 or P'_0. The whole other B label is *only* obtained by conjugation.
        d = self.d
        v = cofactors()
        vals = []
        changed = 0
        for m in sorted(set(v[0]) | set(v[1])):
            h = v[1][m]
            k = -v[0][m]
            term = m + (0,) * 7
            t = [(-1, h), (1 - direction, k)]
            t = [(j % d, sign) for j, sign in t if sign]
            if model == "odd":
                # One copy of the complete orbit plus (1-H^{-1}) times the signed term.
                p = Counter(range(d))
                for j, sgn in t:
                    p[j] += sgn
                    p[(j - 1) % d] -= sgn
                assert min(p.values()) >= 0 and p.total() == d
                vals += [self.add(term, self.power(H, j)) for j in p.elements()]
            elif model == "two":
                assert d == 2 and b >= 12
                u = [self.power(H, j + (sgn < 0)) for j, sgn in t]
                if b % 2 and h and not k and not changed:
                    # An extra norm character of order three lives in an auxiliary coordinate.
                    plus = self.add(u[0], H)
                    u = [self.add(plus, O), self.add(plus, self.power(O, 2))]
                    changed += 1
                vals += self.twist(u, term)
            else:
                assert model == "signed" and d in (3, 5)
                if h and k and changed < (2 if d == 3 and b == 10 else b % 2):
                    assert h == k
                    t = [(j, -h) for j in range(d) if j not in {a for a, _ in t}]
                    changed += 1
                vals += [
                    self.add(term, self.power(H, j), self.power(E, int(sgn < 0)))
                    for j, sgn in t
                ]
        step = d if model == "odd" else 2
        pad = (
            [self.power(H, j) for j in range(d)]
            if model == "odd"
            else [ZERO, H if model == "two" else E]
        )
        assert len(vals) <= b and (b - len(vals)) % step == 0
        return vals + pad * ((b - len(vals)) // step)

    def pair(self, a, b, direction, model):
        d = self.d
        if model == "blocks":
            return self.blocks(a, False, not direction), self.blocks(
                b, True, not direction
            )
        if model == "orbit":
            return self.arc(d, False, not direction) * (a // d), self.arc(
                d, True, not direction
            ) * (b // d)
        p = self.minors(direction, b, model)
        u = self.power(A, direction + 1)
        unit = self.add(L, R, self.power(u, -1))
        if model == "signed":
            f = [E] + [self.power(H, j) for j in range(1, d)]
            t = self.add(D, A)
        elif model == "two":
            f = [ZERO, self.add(H, O)] if b % 2 else [ZERO]
            t = ZERO
        else:
            assert model == "odd"
            f = [ZERO]
            t = ZERO
        assert a % len(f) == 0
        return self.twist(f, u) * (a // len(f)), self.twist(p, unit, t)


class Extra(Words):
    """Use a separate order-three norm character when H has order two."""

    def add(self, *keys):
        t = super().add(*keys)
        return t[:-1] + (sum(k[-1] for k in keys) % 3,)


def witness(a, b, d, model):
    g = Extra(d) if model == "two" else Words(d)
    f = [g.pair(a, b, i, model) for i in (0, 1)]
    assert all(len(u) == a and len(v) == b for u, v in f)
    x, y = g.compare(f)
    sizes = [(Counter(u) - Counter(v)).total() for u, v in zip(x, y, strict=True)]
    assert min(sizes) > 0
    return {"ranks": [a, b], "order": d, "model": model, "different_entries": sizes}


def eight(d, cycles):
    """Clear the rotated signed expressions by eight complete orbits."""
    assert d >= 3 and cycles >= 8
    g = Words(d)
    s = g.power(Z, 2)
    r = g.power(X, -2)
    v = cofactors()

    def diff(row, factor):
        u = Counter()
        for m, num in row.items():
            t = g.add(factor, tuple(2 * j for j in m) + (0,) * 7)
            u[t] += num
            u[g.add(t, r)] -= num
        return u

    x, y = diff(v[0], ZERO), diff(v[1], s)
    need = {m: max(0, x[m], -y[m]) for m in set(x) | set(y)}
    assert sum(need.values()) == 8 and max(need.values()) == 1
    assert (sum(v > 0 for v in x.values()), sum(v < 0 for v in y.values())) == (6, 6)
    # Here X,Y,Z,W represent half powers of the ratios, so beta=X and
    # (M beta)^{-1}=Y Z W.  The first coordinates of A and B have been
    # encoded before applying the involution.
    data = []
    for sign in (-1, 1):
        a = g.add(Z, g.power(A, -sign))
        raw = Counter()
        for m, n in need.items():
            for j in range(d):
                raw[g.add(m, g.power(H, j))] += (
                    n + y[m] * (j == 0) - x[m] * (j == sign % d)
                )
        for j in range(d):
            raw[g.power(H, j)] += cycles - 8
        assert min(raw.values()) >= 0 and raw.total() == cycles * d
        b = g.twist(list(raw.elements()), g.power(g.add(Y, Z, W, a), -1))
        data.append(g.rows([a], b))
    u, vv = data
    assert u != vv
    for z, t in PHASES:
        weights = g.power(z, 2), g.power(t, 2)
        assert g.observe(u, *weights) == g.observe(vv, *weights)
    return {
        "ranks": [1, d * cycles],
        "orbit": d,
        "cycles": cycles,
        "positive_corrections": sorted(
            [tuple(k // 2 for k in m[:4]) for m, j in need.items() if j]
        ),
        "differences": [
            (Counter(a) - Counter(b)).total() for a, b in zip(u, vv, strict=True)
        ],
    }


def exceptional(n):
    """Classify triples in two copies of C_n without detecting rank numerically."""
    g = list(product(range(n), repeat=2))
    table = {x: [(x[0] * h + x[1] * k) % n for h, k in g] for x in g}
    masks = []
    for x, z in product(g[1:], repeat=2):
        if x == z:
            continue
        sx, sz = table[x], table[z]
        nonzero = generic = first = second = 0
        for i, (r, t) in enumerate(zip(sx, sz, strict=True)):
            if r or t:
                nonzero |= 1 << i
            if r and t and r != t:
                generic |= 1 << i
            if r and not t:
                first |= 1 << i
            if t and not r:
                second |= 1 << i
        masks.append(((x, z), nonzero, generic, first, second))
    rare = 0
    for p, s, d, x, y in masks:
        for q, t, c, r, w in masks:
            if s & t & (d | c | (x ^ r) | (y ^ w)):
                continue
            assert p == q and all(not (2 * j) % n for row in p for j in row)
            rare += 1
    assert rare == (6 if n % 2 == 0 else 0)
    return [n, len(masks) ** 2, rare]


def price(a, b):
    """Minimum fixed panel under the cofinite Gaussian contract."""
    if min(a, b) < 1:
        raise ValueError("the ranks must be positive")
    a, b = sorted((a, b))
    if a == 1:
        if b <= 11 or b in (15, 21, 25, 35, 49):
            return 3
        return 4 if any(b % k == 0 for k in range(2, isqrt(b) + 1)) else 3
    if a == 2:
        return 3 if b <= 7 or b in (9, 11) else 4
    if a in (3, 4):
        return 3 if (a, b) == (3, 4) or b in (5, 7) else 4
    return 4


def resolved():
    # The 29 residual cases after the uniform bounds, before using
    # the conjugation-preserving lift and positive list constructions.
    ranks = {
        1: (15, 21, 25, 35, 49),
        2: range(3, 12),
        3: (4, 5, 7, 8),
        4: (5, 6, 7, 9, 10, 11),
        5: (6, 7, 8, 9, 11),
    }
    out = [[a, b, price(a, b)] for a, v in ranks.items() for b in v]
    assert len(out) == 29 and all(price(b, a) == p in {3, 4} for a, b, p in out)
    assert sum(p == 3 for _, _, p in out) == 17
    return out


def mult(c, h):
    """Arithmetic over Z[i,zeta_3] in the basis 1,i,zeta_3,i*zeta_3."""
    a, b = c[:2], c[2:]
    r, s = h[:2], h[2:]
    x, y, z, t = gm(a, r), gm(b, s), gm(a, s), gm(b, r)
    return x[0] - y[0], x[1] - y[1], z[0] + t[0] - y[0], z[1] + t[1] - y[1]


def local(key):
    x, y, z, w, l, r, a, h, d, e, o = key
    assert a == h == d == 0
    # (1,1), (T,T^2), (T^3,T) with base twists chi^(-1), chi^(-2), etc.
    m = 2 * (x + 2 * y + 3 * z + w) - 4 * l - 3 * r
    return m, e, o


def evaluation():
    # pi=5+4i, Norm(pi)=41, residue 2 mod 13 has order 12.
    g = Words(3)
    v, w = g.compare([g.pair(6, 7, k, "blocks") for k in range(2)])
    terms = [(g.observe(v, s, t), g.observe(w, s, t)) for s, t in PHASES]
    # Give the second polynomial a different root order to force a fresh expansion.
    terms += list(zip(v, w, strict=True))
    N = max(abs(local(t)[0]) for pair in terms for row in pair for t in row)
    pi = (5, 4)
    roots = {}

    def val(key):
        if key not in roots:
            m, e, j = local(key)
            x, y = gp(pi if m >= 0 else (pi[0], -pi[1]), 4 * abs(m))
            scale = (-1) ** e * 41 ** (2 * (N - abs(m)))
            a, b = ((1, 0), (0, 1), (-1, -1))[j]
            roots[key] = (x * scale * a, y * scale * a, x * scale * b, y * scale * b)
        return roots[key]

    def polynomial(words):
        c = [(1, 0, 0, 0)]
        for t in words:
            r = val(t)
            c.append((0, 0, 0, 0))
            for j in range(len(c) - 1, 0, -1):
                c[j] = tuple(
                    a - b for a, b in zip(c[j], mult(r, c[j - 1]), strict=True)
                )
        assert any(c[-1])
        return c

    reports = []
    for i, (u, vv) in enumerate(terms):
        p, q = polynomial(u), polynomial(reversed(vv))
        assert len(p) == len(q) == (169 if i < 3 else 43)
        assert (p == q) == (i < 3)
        digest = sha256()
        for row in (p, q):
            for t in row:
                digest.update((" ".join(map(hex, t)) + "\n").encode())
        reports.append(
            [
                len(p) - 1,
                sum(m != n for m, n in zip(p, q, strict=True)),
                digest.hexdigest(),
            ]
        )
    return {"prime": pi, "common_denominator_power": 2 * N, "coefficients": reports}


def run():
    cases = [(3, 3, 3, "orbit"), (4, 8, 4, "orbit"), (10, 15, 5, "orbit")]
    cases += [
        (i, j, 3, "blocks") for i, j in [(6, 6), (6, 7), (7, 8), (8, 11), (13, 17)]
    ]
    cases += [
        (i, j, 2, "two") for i, j in [(1, 12), (1, 14), (1, 48), (2, 13), (4, 15)]
    ]
    cases += [(1, i, j, "odd") for i, j in [(33, 3), (55, 5), (77, 7)]]
    cases += [
        (i, j, i, "signed")
        for i, j in [
            (3, 10),
            (3, 11),
            (3, 12),
            (3, 13),
            (5, 12),
            (5, 13),
            (5, 14),
            (5, 17),
        ]
    ]
    return {
        "exceptional": [exceptional(n) for n in range(2, 7)],
        "independent_conjugation": [witness(*c) for c in cases],
        "eight_orbits": [
            eight(d, m) for d, m in [(3, 8), (3, 9), (5, 9), (7, 8), (11, 11)]
        ],
        "split_prime": evaluation(),
        "resolved": resolved(),
    }
