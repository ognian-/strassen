"""Both scalar marks installed. Track every rational branch in one projective variable."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations

from ..fiftyseven._singlecell import R, dot, roots

# Balanced Kronecker evaluation. Coefficient norms bounded separately in the chapter.
S = 1 << 1024
ALL = tuple(range(1, 16))
PAIRS = list(combinations(ALL, 2))
SEEDS = [((1, 2), (4, 8)), ((1, 2), (3, 4)), ((1, 2), (4, 7))]


def coefficients(v):
    out = []
    while v:
        t = (v + S // 2) % S - S // 2
        out.append(t)
        v = (v - t) // S
    return out


@cache
def points(v):
    a = coefficients(v)
    assert a and max(map(abs, a)) < S // 4
    if len(a) == 1:
        return frozenset()
    if len(a) == 2:
        return frozenset([Q(-a[0], a[1])])
    return roots(R.from_dict({(j,): x for j, x in enumerate(a) if x}))


class Guard:
    def __init__(self):
        self.seen = set()

    def __call__(self, p):
        if p:
            self.seen.add(abs(p))
        return bool(p)

    def special(self):
        return sorted({x for v in self.seen for x in points(v)})


def mm(A, B):
    a, b, c, d = A
    e, f, g, h = B
    out = (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)
    return out if next(v for v in out if v) > 0 else tuple(-z for z in out)


@cache
def arrow(i, j):
    (a, b), (c, d) = i, j
    u, v, w, z = dot(a, c), dot(a, d), dot(b, c), dot(b, d)
    if not (u or v or w or z):
        return ()
    if u * z == w * v:
        return None
    return w, z, -u, -v


def act(A, U):
    a, b, c, d = A
    x, y = U
    return a * x + b * y, c * x + d * y


def install(q1, q2):
    return sorted(
        {mm(arrow(q2, p), arrow(p, q1)) for p in PAIRS if arrow(p, q1) and arrow(q2, p)}
    )


def agree(p, q, nz):
    return not nz(p[0] * q[1] - p[1] * q[0])


def overlap(P, q, nz):
    (a, b), v = q
    return any(
        a ^ b == x ^ y and (agree(u, v, nz) or agree(u, v[::-1], nz)) for (x, y), u in P
    )


def choose(opts, nz, n=3, L=(), used=0):
    if len(L) >= n:
        yield L
    for i, (p, u) in enumerate(opts):
        a, b = p
        if (used >> a) & 1 or (used >> b) & 1:
            continue
        if overlap(L, (p, u), nz):
            continue
        yield from choose(
            opts[i + 1 :], nz, n, (*L, (p, u)), used | (1 << a) | (1 << b)
        )


def allowed(P, nz, occupied=()):
    for p in PAIRS:
        if any(set(p) & set(q) for q, _ in occupied):
            continue
        u = None
        for q, v in P:
            A = arrow(p, q)
            if A is None:
                break
            if not A:
                continue
            t = act(A, v)
            if not (nz(t[0]) and nz(t[1]) and nz(sum(t))):
                break
            if u and not agree(u, t, nz):
                break
            u = t
        else:
            assert u
            if not overlap(occupied, (p, u), nz):
                yield p, u


def remaining(P):
    return tuple(j for j in ALL if all(j not in w for w, s in P))


def image(P, free):
    return {
        y: tuple(sum(x * dot(k, y) for k, x in zip(w, v, strict=True)) for w, v in P)
        for y in free
    }


def cross(x, y):
    a, b, c = x
    d, e, f = y
    return b * f - c * e, c * d - a * f, a * e - b * d


def ip(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def triple(D, Y, nz):
    Z = [D[i] for i in Y]
    rows = list(zip(*Z, strict=True))
    for a, b in combinations(rows, 2):
        c = cross(a, b)
        if any(map(nz, c)):
            if not all(map(nz, c)) or not nz(sum(c)) or any(nz(ip(r, c)) for r in rows):
                return False
            return c
    v = next((a for a in rows if any(map(nz, a))), None)
    if v and (sum(map(nz, v)) == 1 or all(not nz(a - v[0]) for a in v)):
        return False
    return None


def triples(D, nz):
    out = {}
    for Y in combinations(D, 3):
        v = triple(D, Y, nz)
        if v is not False:
            out[Y] = v
    return out


def covers(D, nz):
    assert len(D) == 9
    T = triples(D, nz)
    for i, j in combinations(T, 2):
        if any(a in j for a in i):
            continue
        k = tuple(a for a in D if a not in i + j)
        if k not in T or k < j:
            continue
        yield tuple((p, T[p]) for p in (i, j, k))


def rank(A, nz):
    # Division-free row elimination on at most five columns.
    A = list(A)
    dim = 0
    while A:
        a = A.pop()
        j = next((i for i, x in enumerate(a) if nz(x)), None)
        if j is None:
            continue
        A = [tuple(a[j] * y - r[j] * x for x, y in zip(a, r, strict=True)) for r in A]
        dim += 1
    return dim


def support(D, Y, nz, r=1):
    if len(Y) == 3 and r == 1:
        return triple(D, Y, nz) is not False
    # r independent relations needed, and the sum must not kill them all.
    Z = [D[i] for i in Y]
    values = list(zip(*Z, strict=True))
    d = rank(values, nz)
    return d <= len(Y) - r and rank([*values, (1,) * len(Y)], nz) > d


def more(P, Q, nz, counts, examples):
    D = image(Q, remaining(P))
    W = remaining(Q)
    for A in covers(D, nz):
        counts["triple_rows"] += 1
        if any(z is None for p, z in A):
            examples.append(["row freedom", P, Q, A])
            continue
        D1 = image(P + A, W)
        for B in covers(D1, nz):
            counts["seven"] += 1
            examples.append(["seven", P, Q, A, B])
        for d in (3, 4):
            for Y in combinations(W, d):
                if not support(D1, Y, nz):
                    continue
                left = tuple(z for z in W if z not in Y)
                if support(D1, left, nz, 3):
                    counts["eight with three"] += 1
                    examples.append(["eight", P, Q, A, Y, left])


def two(P, Q, nz, counts, examples):
    # Two remaining scalar triples and five conic addresses.
    W = remaining(Q)
    D = image(P, W)
    T = triples(D, nz)
    for a, b in combinations(T, 2):
        if any(x in b for x in a):
            continue
        Z = tuple(x for x in W if x not in a + b)
        if not support(D, Z, nz, 3):
            continue
        rows = list(zip(*(D[x] for x in Z), strict=True))
        d = rank(rows, nz)
        if any(
            rank([tuple(r[j] for j in Y) for r in rows], nz) != d
            for Y in combinations(range(5), 2)
        ):
            continue
        counts["conics"] += 1
        if d < 2 or not T[a] or not T[b]:
            examples.append(["conic freedom", P, Q, a, b, Z, T[a], T[b], d])
            continue
        i, j = next(
            (i, j)
            for i, j in combinations(range(len(P)), 2)
            if nz(rows[i][0] * rows[j][1] - rows[i][1] * rows[j][0])
        )
        f, g = rows[i], rows[j]

        def restrict(x, Z=Z, f=f, g=g):
            r = [dot(x, y) for y in Z]
            return tuple(
                ip(cross((f[0], f[1], f[k]), (g[0], g[1], g[k])), (r[0], r[1], r[k]))
                for k in range(2, 5)
            )

        V = image((*Q, (a, T[a]), (b, T[b])), remaining(P))
        V = {x: v + restrict(x) for x, v in V.items()}
        if len(P) == 3:
            for A in covers(V, nz):
                examples.append(["conic with three", P, Q, a, b, Z, A])
                counts["surviving conic"] += 1
        else:
            assert len(P) == 4
            for Y in combinations(V, 3):
                if triple(V, Y, nz) is False:
                    continue
                rem = tuple(x for x in V if x not in Y)
                if support(V, rem, nz):
                    examples.append(["conic with four", P, Q, a, b, Z, Y])
                    counts["surviving conic"] += 1


def trial(q1, q2, H, t, nz):
    counts = Counter()
    examples = []
    u = (S, 1) if t is None else (t.numerator, t.denominator)
    v = act(H, u)
    Q = ((q1, u), (q2, v))
    if not all(nz(x) and nz(y) and nz(x + y) for x, y in (u, v)) or overlap(
        Q[:1], Q[-1], nz
    ):
        return counts, examples
    opts = list(allowed(Q, nz))
    for P in choose(opts, nz):
        counts[len(P)] += 1
        assert len(P) <= 4
        two(P, Q, nz, counts, examples)
        extra = list(allowed(P, nz, Q))
        for cols in choose(extra, nz, 1):
            counts["joint"] += 1
            assert len(P) == 3 and len(cols) == 1
            more(P, Q + cols, nz, counts, examples)
    return counts, examples
