"""Integral harmonic cycles, character tests, and chamber translations for Sp4."""

import hashlib
import json
from collections import Counter, defaultdict, deque
from itertools import combinations, permutations, product
from math import gcd, prod

PINS = {
    "theory232-parahoric-shadow.json": "e9178e8dacfb4e88e2d54f3d6c36ad379ab832d8337acf2f8e31f93560469435",
    "theory233-building-link.json": "c561cc79a2b1d556f77adf6b6191e0ca9e3cf05c1b4874b03adaeeeddb43bc19",
    "theory235-frontier.json": "7943bec921cd863b9f15ee16e6acb2948e52b00731bb7dec979215e2213ac1a7",
}


class Field:
    """Small prime fields and F4 with T²=T+1."""

    def __init__(self, q):
        assert q in (2, 3, 4, 5, 7)
        self.q = q
        self.p = 2 if q == 4 else q
        self.r = range(q)

    def add(self, *v):
        if self.q != 4:
            return sum(v) % self.q
        out = 0
        for a in v:
            out ^= a
        return out

    def neg(self, a):
        return a if self.q == 4 else (-a) % self.q

    def mul(self, a, b):
        if self.q != 4:
            return a * b % self.q
        return ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))[a][b]

    def norm(self, v):
        a = next(x for x in v if x)
        t = next(b for b in self.r if self.mul(a, b) == 1)
        return tuple(self.mul(t, x) for x in v)

    def plane(self, x, y):
        return self.norm(
            [
                self.add(self.mul(x[i], y[j]), self.neg(self.mul(x[j], y[i])))
                for i, j in combinations(range(4), 2)
            ]
        )

    def tr(self, a):
        return self.add(a, self.mul(a, a)) if self.q == 4 else a

    def columns(self, u):
        a, b, c, d = u
        return (
            (1, 0, 0, 0),
            (a, 1, 0, 0),
            (b, d, 1, 0),
            (c, self.add(b, self.neg(self.mul(a, d))), self.neg(a), 1),
        )

    def pair(self, x, y):
        return self.add(
            self.mul(x[0], y[3]),
            self.mul(x[1], y[2]),
            self.neg(self.mul(x[2], y[1])),
            self.neg(self.mul(x[3], y[0])),
        )

    def us(self, u, v):
        a, b, c, d = u
        x, y, z, t = v
        return (
            self.add(a, x),
            self.add(b, y, self.mul(a, t)),
            self.add(
                c,
                z,
                self.mul(a, self.add(y, self.neg(self.mul(x, t)))),
                self.neg(self.mul(b, x)),
            ),
            self.add(d, t),
        )

    def apartment(self, u):
        A, B, D, C = self.columns(u)
        assert self.pair(A, C) == self.pair(B, D) == 1
        L = [A, B, C, D]
        out = []
        for i, v in enumerate(L):
            w = L[(i + 1) % 4]
            assert not self.pair(v, w)
            z = self.plane(v, w)
            out.extend([(self.norm(v), z), (self.norm(w), z)])
        return out


class Gallery:
    def __init__(self, q):
        self.F = F = Field(q)
        self.U = list(product(range(q), repeat=4))
        self.legs = [F.apartment(u) for u in self.U]
        self.origin = self.legs[0][0]
        self.rows = defaultdict(dict)
        for i, edges in enumerate(self.legs):
            for j, e in enumerate(edges):
                self.rows[e][i] = (-1) ** j
        self.edges = sorted(self.rows)
        self.N = (q + 1) ** 2 * (q * q + 1)
        assert len(self.edges) == self.N
        self.stars = defaultdict(set)
        for e in self.edges:
            for a in e:
                self.stars[a].add(e)
        assert len(self.stars) == 2 * (q + 1) * (q * q + 1) and {
            len(v) for v in self.stars.values()
        } == {q + 1}
        self.neighbors = {e: self.stars[e[0]] | self.stars[e[1]] for e in self.edges}
        self.opp = [W[4] for W in self.legs]
        assert all(self.rows[e] == {j: 1} for j, e in enumerate(self.opp))
        levels = self.dist(self.origin)
        assert set(self.opp) == {e for e in self.edges if levels[e] == 4}
        assert Counter(levels.values()) == {
            0: 1,
            1: 2 * q,
            2: 2 * q**2,
            3: 2 * q**3,
            4: q**4,
        }
        assert all(
            sum(v.values()) == (-1) ** levels[z] * q ** (4 - levels[z])
            for z, v in self.rows.items()
        )
        assert len(self.edges) - len(self.stars) + 1 == len(self.legs)
        self.stabs = [set(self.rows[e]) for e in self.legs[0]]
        for k, (a, b, c, d) in enumerate(self.U):
            checks = [
                True,
                a == 0,
                a == c == 0,
                a == b == c == 0,
                a == b == c == d == 0,
                b == c == d == 0,
                b == d == 0,
                d == 0,
            ]
            assert [(k in t) for t in self.stabs] == checks

    def dist(self, u):
        seen = {u: 0}
        todo = deque([u])
        while todo:
            s = todo.popleft()
            for a in self.neighbors[s]:
                if a not in seen:
                    seen[a] = seen[s] + 1
                    todo.append(a)
        return seen

    def gram(self):
        return [
            [
                sum((-1) ** k * self.rows[e].get(j, 0) for k, e in enumerate(w))
                for j in range(len(self.U))
            ]
            for w in self.legs
        ]

    def returns(self, full=True):
        # Integer coordinates of N times the projected chamber units.
        q = self.F.q
        selected = (
            self.edges if full else list(dict.fromkeys(self.legs[0] + self.legs[-1]))
        )
        lifts = []
        for z in selected:
            h = {e: (-1) ** k * q ** (4 - k) for e, k in self.dist(z).items()}
            assert not any(sum(h[e] for e in S) for S in self.stars.values())
            assert all(
                sum((-1) ** k * h[w] for k, w in enumerate(W))
                == self.N * self.rows[z].get(i, 0)
                for i, W in enumerate(self.legs)
            )
            lifts.append([h[z] for z in self.opp])
        return selected, lifts

    def detect(self, full=True):
        q, p = self.F.q, self.F.p
        levels = self.dist(self.origin)
        selected, lifts = self.returns(full)
        summaries = []
        for i, j in [(0, 0), (1, 0), (0, 1), (1, 1)]:
            chi = [
                self.F.tr(self.F.add(self.F.mul(i, a), self.F.mul(j, d)))
                for a, _, _, d in self.U
            ]
            scale = [self.N, (q + 1) * (q * q + 1), 1][i + j]

            def reading(entries, chi=chi):
                # Exact coordinates of a sum of powers of a primitive p-th root.
                A = [0] * p
                for a, c in entries:
                    A[chi[a]] += c
                return tuple(v - A[-1] for v in A[:-1])

            row = {z: reading(v.items()) for z, v in self.rows.items()}
            test = [reading(enumerate(r)) for r in lifts]
            assert test == [
                tuple(x * (self.N // scale) for x in row[z]) for z in selected
            ]
            if i + j == 2:
                assert {z for z, v in row.items() if any(v)} == set(self.opp)
            hits = Counter(levels[z] for z, v in row.items() if any(v))
            exact = gcd(*(a for r in test for a in r))
            assert exact == self.N // scale
            expected = [
                {0: 1, 1: 2 * q, 2: 2 * q * q, 3: 2 * q**3, 4: q**4},
                {k: q**k for k in range(1, 5)},
                {4: q**4},
            ][i + j]
            assert hits == expected
            summaries.append(
                {
                    "a_d": [i, j],
                    "multiplicity_by_radius": [hits[k] for k in range(5)],
                    "content": exact,
                }
            )
        return len(selected), summaries

    def old_incidence(self):
        # 233 orders the last two vectors oppositely to 235.
        def switch(w):
            return self.F.norm([w[0], w[1], w[3], w[2]])

        chambers = [
            (switch(x), tuple(sorted(switch(v) for v, _ in self.stars[t])))
            for x, t in self.edges
        ]
        A = sorted({x for x, v in chambers})
        B = sorted({v for x, v in chambers})
        return [[int(a in b) for b in B] for a in A]


def profile(q):
    k = q + 1
    m = q * q + 1
    u = q * (q - 1) ** 2 // 2
    v = q * (q + 1) ** 2 // 2 - 2
    f = {1: q**4 - 1 - u - v, k: u, k * m: v, k * k * m: 1}
    N = k * k * m
    assert prod(a**e for a, e in f.items()) == k ** (q * (q * q + 1)) * m ** (
        q * (q + 1) ** 2 // 2 - 1
    )
    return [[a, f[a], f.get(N // a, 0)] for a in f]


def smith_local(A, p, h):
    """Eliminate units over Z/p^(h+1), then strip one common p and repeat."""
    size = len(A)
    assert len(A[0]) == size
    n = p ** (h + 1)
    B = [[a % n for a in row] for row in A]
    out = []
    for z in range(h + 1):
        keep = []
        pivots = {}
        for w in B:
            for i, g in pivots.items():
                c = w[i]
                if c:
                    w = [(a - c * b) % n for a, b in zip(w, g, strict=True)]
            j = next((i for i, c in enumerate(w) if c % p), None)
            if j is None:
                keep.append(w)
            else:
                r = pow(w[j], -1, n)
                pivots[j] = [a * r % n for a in w]
        # An earlier row without a unit may still have nonzero entries in
        # columns pivoted later. Clear those entries before reducing further.
        for w in keep:
            for i, g in pivots.items():
                c = w[i]
                if c:
                    w[:] = [(a - c * b) % n for a, b in zip(w, g, strict=True)]
        out += [p**z] * len(pivots)
        B = [[x // p for i, x in enumerate(w) if i not in pivots] for w in keep]
        n //= p
        if not B:
            break
    assert not B and len(out) == size
    return out


def verify_smith(A, q):
    N = (q + 1) ** 2 * (q * q + 1)
    T = N
    f = [1] * len(A)
    for p in range(2, N + 1):
        if T == 1:
            break
        if T % p == 0:
            h = 0
            while T % p == 0:
                h += 1
                T //= p
            f = [a * b for a, b in zip(f, smith_local(A, p, h), strict=True)]
    return sorted(Counter(f).items())


def X(a):
    return a, 0, 0, 0


def Y(d):
    return 0, 0, 0, d


def common(F):
    q = F.q
    U = set(product(F.r, repeat=4))
    a = [X(i) for i in F.r]
    b = [Y(i) for i in F.r]
    e = X(0)
    distance = {e: 0}
    todo = deque([e])
    while todo:
        g = todo.popleft()
        for h in (X(1), X(F.neg(1)), Y(1), Y(F.neg(1))):
            v = F.us(g, h)
            if v not in distance:
                distance[v] = distance[g] + 1
                todo.append(v)
    xy = F.us(X(1), Y(1))

    def probe(A):
        return int(e in A) - int(xy in A)

    readings = [
        probe(set(a)),
        probe(set(b)),
        probe(U),
        probe({F.us(g, h) for g in a for h in b}),
        probe({F.us(h, g) for g in a for h in b}),
    ]
    assert readings == [1, 1, 0, 0, 1]
    if q == 3:
        assert set(distance) == U
    return {
        "size": len(distance),
        "counts": sorted(Counter(distance.values()).items()),
        "W0_sums": readings,
    }


def normalizer():
    F = Field(3)
    J = F.columns(X(0))
    pairs = [[F.pair(u, v) for v in J] for u in J]
    proper = []
    torus = []
    lifts = []
    for p in permutations(range(4)):
        for t in product((1, 2), repeat=4):
            if all(
                pairs[p[i]][p[j]] * t[i] * t[j] % 3 == pairs[i][j]
                for i, j in product(range(4), repeat=2)
            ):
                proper.append((p, t))
                if p == (0, 1, 2, 3):
                    a, b, _, _ = t
                    torus.append(
                        sum(
                            all(
                                v * w % 3 == v
                                for v, w in zip(u, (a * b, a * b, 1, 1), strict=True)
                            )
                            for u in product(F.r, repeat=4)
                        )
                    )
                if p == (3, 1, 2, 0):
                    lifts.append([t[j] * t[p[j]] % 3 for j in range(4)])
    assert len(proper) == 32 and len({p for p, t in proper}) == 8
    assert lifts == [[2, 1, 1, 2]] * 4 and sorted(torus) == [9, 9, 81, 81]
    return {
        "order": len(proper),
        "fiber": len(lifts),
        "squares": lifts,
        "torus_cycle_traces": sorted(torus),
    }


def block(F, B, C, D):
    q = F.q
    k = q + 1
    if B == C == 0:
        if D == 0:
            s = k * (q * q + 1)
            return "trivial", [[s * (1 + int(i == j)) for j in F.r] for i in F.r]
        return "constant", [[int(i == j) + q * q + q + 1 for j in F.r] for i in F.r]
    R = {x for x in F.r if F.add(D, F.mul(B, x), F.mul(C, F.mul(x, x))) == 0}
    E = {x for x in R if F.add(B, F.mul(C, F.add(x, x))) == 0}
    if not C:
        assert len(R) == 1 and not E
        name = "linear"
    elif not R:
        name = "empty"
    elif E:
        assert len(E) == len(R) == 1
        name = "double"
    else:
        assert len(R) == 2
        name = "split"
    return name, [
        [
            1
            + q * int(C == 0)
            + int(i == j) * (1 + q * int(i in R) + q * q * int(i in E))
            for j in F.r
        ]
        for i in F.r
    ]


def fourier(F):
    q = F.q
    types = Counter()
    allf = Counter()
    for b, c, d in product(F.r, repeat=3):
        name, B = block(F, b, c, d)
        types[name] += 1
        for a, k in verify_smith(B, q):
            allf[a] += k
    assert allf == {a: k for a, k, b in profile(q)}
    return dict(types)


def transformed(G):
    """Independently apply the actual Gram matrix to additive character columns."""
    F = G.F

    def select(b, c, d, s):
        return F.tr(
            F.add(
                F.mul(b, s[1]), F.mul(c, F.add(s[2], F.mul(s[0], s[1]))), F.mul(d, s[3])
            )
        )

    R = G.gram()
    bank = {u: j for j, u in enumerate(G.U)}
    for b, c, d in product(F.r, repeat=3):
        _, matrix = block(F, b, c, d)
        phase = [select(b, c, d, s) for s in G.U]
        for x in F.r:
            row = R[bank[X(x)]]
            z = [[0] * F.p for _ in F.r]
            for u, r, i in zip(G.U, row, phase, strict=True):
                z[u[0]][i] += r
            for y in F.r:
                z[y][0] -= matrix[x][y]
                assert len(set(z[y])) == 1
    return F.q**5


def arithmetic(q):
    G = Gallery(q)
    trials, stats = G.detect(full=q <= 3)
    H = profile(q)
    facts = {
        "smith_factors_gram_translates": H,
        "chambers": len(G.edges),
        "vertices": len(G.stars),
        "opposite": len(G.opp),
        "returns_checked": trials,
        "probes": stats,
        "quadratics": fourier(G.F),
    }
    if q <= 4:
        A = G.gram()
        assert verify_smith(A, q) == [(a, t) for a, t, v in H]
        facts["actual_size"] = len(A)
    if q <= 3:
        facts["compared_fourier_entries"] = transformed(G)
        # Compare translates as columns in the apartment basis by inspecting their
        # coordinates on the opposite flags. These 81 (or 16) columns suffice.
        R = []
        for e in G.opp:
            h = G.dist(e)
            R.append([(-1) ** h[s] * q ** (4 - h[s]) for s in G.opp])
        assert verify_smith(R, q) == [(a, v) for a, t, v in H]
        assert all(
            sum(x * y for x, y in zip(row, col, strict=True)) == G.N * int(a == b)
            for a, row in enumerate(A)
            for b, col in enumerate(R)
        )
    return facts


def digest(z):
    return hashlib.sha256(
        json.dumps(z, sort_keys=True, separators=(",", ":")).encode("ascii")
    ).hexdigest()


def old_panel(root):
    for name, pin in PINS.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == pin
    a, b, c = [json.loads((root / name).read_bytes()) for name in PINS]
    G = Gallery(3)
    assert b["FiniteBuilding"]["incidence_matrix_digest"] == digest(G.old_incidence())
    assert b["AddressedApartmentFold"]["fibre_over_each_chamber"] == len(G.opp)
    assert b["AddressedApartmentFold"]["normalizer_order"] == normalizer()["order"]
    assert a["MinimalActionGroupoid"]["arrows"] == normalizer()["order"] // 2 * 8
    D = common(G.F)
    assert c["U_F3_CayleyCongruence"]["distance_profile"] == {
        str(k): v for k, v in D["counts"]
    }
    return list(PINS)


def run():
    return {
        "legacy": PINS,
        "normalizer": normalizer(),
        "common": common(Field(3)),
        "fields": {str(q): arithmetic(q) for q in (2, 3, 4, 5, 7)},
    }
