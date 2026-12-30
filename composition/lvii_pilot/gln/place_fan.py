"""Independent checks for labelled place hulls, mixed volumes and size budgets.

The volume oracle knows no places or fans. Its inputs are finite lists of
integer points in a common coordinate space. It uses the exposed-face
recursion with exact integer normals and projected rational coefficients.
"""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd, isqrt
from random import Random


def dot(x, y):
    return sum(a * b for a, b in zip(x, y, strict=True))


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y, strict=True))


def drop(x, i):
    return x[:i] + x[i + 1 :]


def reduced(ps):
    pts = sorted(set(ps))
    return tuple(sub(p, pts[0]) for p in pts)


def primitive(x):
    d = gcd(*x)
    if not d:
        return None
    if next(u for u in x if u) < 0:
        d = -d
    return tuple(u // d for u in x)


@lru_cache(maxsize=2048)
def directions(P):
    return tuple(sorted({primitive(sub(a, b)) for a, b in combinations(P, 2)}))


@lru_cache(maxsize=16384)
def det(rows):
    if not rows:
        return 1
    return sum(
        (-1) ** i * x * det(tuple(drop(y, i) for y in rows[1:]))
        for i, x in enumerate(rows[0])
        if x
    )


@lru_cache(maxsize=8192)
def perpendicular(rows):
    return primitive(
        tuple(
            (-1) ** i * det(tuple(drop(x, i) for x in rows))
            for i in range(len(rows) + 1)
        )
    )


def mixed(*polys):
    assert len(polys) and all(P and all(len(x) == len(polys) for x in P) for P in polys)
    return _mixed(tuple(sorted(map(reduced, polys), key=lambda p: (len(p), p))))


@lru_cache(maxsize=16384)
def _mixed(polys):
    n = len(polys)
    if len(polys[0]) < 2:
        return 0
    if n == 1:
        return polys[0][-1][0]
    if len(polys[-1]) == 2:
        return abs(det(tuple(P[1] for P in polys)))
    # Orient area normals both ways. A nonzero face coefficient needs
    # one independent chord from every face, even for flat bodies.
    total = F()
    for u, j, weight in surface(polys[:-1]):
        total += weight * max(dot(x, u) for x in polys[-1])
    assert total.denominator == 1 and total >= 0
    return int(total)


@lru_cache(maxsize=4096)
def surface(polys):
    out = []
    normals = {perpendicular(rows) for rows in product(*map(directions, polys))}
    normals.discard(None)
    for u in sorted(normals):
        j = next(i for i, v in enumerate(u) if v)
        for v in (u, tuple(-x for x in u)):
            faces = []
            for P in polys:
                maximum = max(dot(x, v) for x in P)
                face = [drop(x, j) for x in P if dot(x, v) == maximum]
                if len(face) < 2:
                    break
                faces.append(face)
            else:
                # The projection's area multiplier is |v_j| / ||v||.
                m = mixed(*faces)
                if m:
                    out.append((v, j, F(m, abs(v[j]))))
    return tuple(out)


def axis(n, i):
    return tuple(int(k == i) for k in range(n))


def auxiliaries(a, b, d=2):
    n = a + b + d - 2
    z = (0,) * n
    A = (z,) + tuple(axis(n, i) for i in range(a))
    B = (z,) + tuple(axis(n, a + i) for i in range(b))
    return (A,) * (a - 1) + (B,) * (b - 1)


def hull(a, b, mask, sign=-1):
    y = [(0,) * (a + b)]
    y += [tuple(sign * t for t in axis(a + b, i)) for i in range(a + b)]
    for i, j in product(range(a), range(b)):
        if mask >> (i * b + j) & 1:
            y.append(tuple(sign * int(k in (i, a + j)) for k in range(a + b)))
    return tuple(y)


def ray(n, i):
    return tuple(1 if i == n else -int(k == i) for k in range(n))


def kink(xs, ys):
    """Positive drops of the right derivative of the concave deficit."""
    z = sorted(set(zip(xs, ys, strict=True)))
    breaks = sorted(
        {
            F(v - y, x - u)
            for (x, y), (u, v) in combinations(z, 2)
            if (x - u) * (v - y) > 0
        }
    )
    m = max(xs)
    prev = m - max(x for x, y in z if y == max(ys))
    out = []
    for t in breaks:
        d = m - max((x * t + y, x) for x, y in z)[1]
        assert prev >= d
        if d < prev:
            out.append((t, prev - d))
        prev = d
    assert prev == 0
    assert sum(t * w for t, w in out) == max(ys) - max(y for x, y in z if x == m)
    return out


def profile(a, b, P):
    X = [[dot(ray(a, i), p[:a]) for p in P] for i in range(a + 1)]
    Y = [[dot(ray(b, j), p[a:]) for p in P] for j in range(b + 1)]
    return sum(map(max, X)), sum(map(max, Y)), [kink(x, y) for x, y in product(X, Y)]


def pairing(x, y):
    a, b, p = x
    c, d, q = y
    return (
        a * d
        + b * c
        - sum(
            i * j * min(s, t)
            for l, r in zip(p, q, strict=True)
            for s, i in l
            for t, j in r
        )
    )


def labelled():
    counts = Counter()
    for a, b in ((1, 1), (1, 3), (2, 2)):
        aux = auxiliaries(a, b)
        for sign in (-1, 1):
            H = [hull(a, b, i, sign) for i in range(1 << (a * b))]
            prof = [profile(a, b, P) for P in H]
            for i, j in combinations_with_replacement(range(len(H)), 2):
                direct = mixed(H[i], H[j], *aux)
                expected = (
                    a * b + (i | j).bit_count() if sign == -1 else 1 + int(bool(i | j))
                )
                assert direct == expected == pairing(prof[i], prof[j])
                counts["as_listed" if sign == -1 else "reflected"] += 1
    return dict(counts)


def arbitrary():
    rng = Random(261211294)
    out = {}
    for a, b, tests in ((1, 1, 16), (2, 1, 18), (1, 3, 7), (2, 2, 10), (3, 2, 4)):
        aux = auxiliaries(a, b)
        vals = []
        for _ in range(tests):
            P, Q = (
                tuple(
                    tuple(rng.randrange(-3, 4) for _ in range(a + b))
                    for _ in range(rng.randrange(3, 6))
                )
                for _ in range(2)
            )
            direct = mixed(P, Q, *aux)
            p, q = profile(a, b, P), profile(a, b, Q)
            assert direct == pairing(p, q)
            assert pairing(p, p) >= 0 and pairing(q, q) >= 0
            assert direct * direct >= pairing(p, p) * pairing(q, q)
            vals.append(direct)
        out[f"{a},{b}"] = vals
    return out


def demand_cost(sizes):
    """Smallest common budget in a convex hull of feasible integer sizes."""
    s = set(sizes)
    assert s
    ans = F(min(max(x) for x in s))
    if (0, 0) in s:
        return ans
    for (x, y), (u, v) in combinations(s, 2):
        if (x - y) * (u - v) < 0:
            t = F(v - u, (x - y) + (v - u))
            ans = min(ans, t * x + (1 - t) * u)
    return ans


def covers(a, b, M):
    """Enumerate all binary covers, then mix separately for each demand."""
    av = [(i, None) for i in range(a)] + [(None, j) for j in range(b)]
    av.extend(
        (i, j) for i, j in product(range(a), range(b)) if not (M >> (b * i + j) & 1)
    )
    hist = {k: set() for k in av}
    for l, r in product(range(1 << a), range(1 << b)):
        if any(
            (M >> (b * i + j) & 1) and not (l >> i & 1 or r >> j & 1)
            for i, j in product(range(a), range(b))
        ):
            continue
        for i, j in av:
            if (i is None or not l >> i & 1) and (j is None or not r >> j & 1):
                hist[i, j].add((l.bit_count(), r.bit_count()))
    z = max(min(max(pair) for pair in s) for s in hist.values())
    x = max(map(demand_cost, hist.values()))
    assert x <= z <= 2 * x
    return x, z


def GF(q):
    modulus = {4: 0b111, 16: 0b10011, 64: 0b1000011}[q]

    def multiply(x, y):
        z = 0
        while y:
            if y & 1:
                z ^= x
            y >>= 1
            x <<= 1
            if x & q:
                x ^= modulus
        return z

    m = [[multiply(x, y) for y in range(q)] for x in range(q)]
    assert all(len(set(a)) == q for a in m[1:])
    return m


def arc(q):
    """Construct the incidence-free rectangle with a Denniston maximal arc."""
    r = isqrt(q)
    m = GF(q)
    beta = next(b for b in range(q) if all(m[x][x] ^ x ^ b for x in range(q)))
    pts = [
        (x, y)
        for x, y in product(range(q), repeat=2)
        if m[x][x] ^ m[x][y] ^ m[beta][m[y][y]] < r
    ]
    # The affine intercept or fixed vertical coordinate labels each line.
    meets = []
    for t in range(q + 1):
        col = Counter(x if t == q else y ^ m[t][x] for x, y in pts)
        meets.extend(col[k] for k in range(q))
    meets.append(0)
    n = q * q + q + 1
    k = r * (q + 1) - q
    assert len(pts) == k and Counter(meets) == {0: k, r: n - k}
    assert k * (q + 1 + r) == n * r
    return {
        "q": q,
        "labels": n,
        "nonincident": k,
        "real": str(F((q + 1) ** 2, 2)),
        "lattice": n - k,
        "form_constant": beta,
    }


def run():
    costs = Counter(covers(3, 3, M) for M in range(512))
    return {
        "binary_pairs": labelled(),
        "integer_polytopes": arbitrary(),
        "size_pairs_3_by_3": {
            f"{x},{y}": count for (x, y), count in sorted(costs.items())
        },
        "projective": [arc(q) for q in (4, 16, 64)],
    }
