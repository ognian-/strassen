"""Common twists over Q(i), cyclic obstructions and exact local Euler readings."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product

AXES = ((0, 0), (1, 0), (0, 1), (1, 1))
FIXED = ((0, 0), (1, 17), (17**3, 17**2))


def sorted_pair(a, b):
    return tuple(sorted(a)), tuple(sorted(b))


def shifts(panel, n):
    return [tuple((a * u + b * w, 0) for a, b in AXES) for u, w in panel]


def add(x, y, n):
    return x[0] + y[0], (x[1] + y[1]) % n


def labels(A, B, n):
    return tuple(
        tuple(sorted(add(x, y, n) for x in A[a] for y in B[b])) for a, b in AXES
    )


def measure(x, weights, n):
    return tuple(
        sorted(add(z, t, n) for r, t in zip(x, weights, strict=True) for z in r)
    )


def cofactor():
    """Formal Z[X,Y,Z,W] check with the first reading at the origin."""
    zero = (0,) * 4
    s, t, z, w = [tuple(int(i == j) for j in range(4)) for i in range(4)]

    def mul(a, b):
        c = Counter()
        for u, x in a.items():
            for v, y in b.items():
                c[tuple(i + j for i, j in zip(u, v, strict=True))] += x * y
        return {k: v for k, v in c.items() if v}

    def sub(a, b):
        c = Counter(a)
        c.subtract(b)
        return {k: v for k, v in c.items() if v}

    v = []
    for j in range(4):
        t0 = Counter()
        for a, b, c in permutations(set(range(4)) - {j}):
            sign = (-1) ** (j + (a > b) + (a > c) + (b > c))
            t0[AXES[b] + AXES[c]] += sign
        assert len(t0) == 6 and sorted(t0.values()) == [-1] * 3 + [1] * 3
        v.append(t0)
    q = sub(mul(v[0], v[3]), mul(v[1], v[2]))
    f = {zero: 1}
    for l in [(zero, s, z), (zero, t, w)]:
        for i, j in combinations(l, 2):
            f = mul(f, {i: 1, j: -1})
    assert f == q or f == sub({}, q)
    return {
        "terms": [len(x) for x in v],
        "product_terms": len(q),
        "unit": 1 if f == q else -1,
    }


def arc(d, panel, powered, sign):
    """Elements are monomials in T and omega of order d. Indices start at zero."""
    cols = [[], []]
    for i, s in enumerate(panel):
        start, stop = (i + 1) % 3, (i + 2) % 3
        for offset in range((stop - start) % d):
            j = (sign * (start + offset + powered * i)) % d
            cols[0].append((sum(panel) - s, j))
            cols[1].append((s, j))
    assert len(cols[0]) == len(cols[1]) == d
    scaled = tuple(sorted((sum(panel) - z, l) for z, l in cols[0]))
    assert scaled == tuple(sorted(cols[1]))
    return sorted_pair(*cols)


def collision(d, panel):
    u, v = zip(*panel, strict=True)
    A, C = (arc(d, u, b, 1) for b in (0, 1))
    B, E = (arc(d, v, b, -1) for b in (0, 1))
    x, y = labels(A, B, d), labels(C, E, d)
    assert x != y
    for i, ((s, t), w) in enumerate(zip(panel, shifts(panel, d), strict=True)):
        for f, g, e, r in [(A, C, s, i), (B, E, t, -i)]:
            p = f[0] + tuple(add(z, (e, 0), d) for z in f[1])
            q = g[0] + tuple(add(z, (e, 0), d) for z in g[1])
            assert sorted(add(z, (0, r), d) for z in p) == sorted(q)
        assert measure(x, w, d) == measure(y, w, d)
    return x, y


def sample_two():
    """All two-entry multisets in {1,-1,T,-T}, allowing repetitions."""
    atoms = tuple(product(range(2), range(2)))
    choices = tuple(combinations_with_replacement(atoms, 2))
    readings = shifts(FIXED, 2)
    seen = {}
    seen_two = {}
    for a, b, c, d in product(choices, repeat=4):
        x = labels((a, b), (c, d), 2)
        obs = tuple(measure(x, w, 2) for w in readings)
        old = seen.setdefault(obs, x)
        assert old == x
        seen_two.setdefault(obs[:2], set()).add(x)
    return {
        "inputs": len(choices) ** 4,
        "distinct": len(seen),
        "first_two_ambiguous": sum(len(s) > 1 for s in seen_two.values()),
    }


def unrelated():
    """Sharpness of the six support points without a product constraint."""
    left, right = [], []
    for j in range(4):
        t = [[], []]
        for a, b, c in permutations(set(range(4)) - {j}):
            sig = (j + (a > b) + (a > c) + (b > c)) % 2
            m = sum(
                q * z
                for q, z in zip(AXES[b] + AXES[c], FIXED[1] + FIXED[2], strict=True)
            )
            t[sig].append((m, 0))
        left.append(tuple(sorted(t[0])))
        right.append(tuple(sorted(t[1])))
    assert left != right
    for w in shifts(FIXED, 1):
        assert measure(left, w, 1) == measure(right, w, 1)
    return {"positive": left, "negative": right}


def gm(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[1] * b[0] + a[0] * b[1])


def gp(x, n):
    y = (1, 0)
    for _ in range(n):
        y = gm(x, y)
    return y


def euler(words, pi, bound):
    """On the split prime pi, clear one common denominator from every root."""
    # T = (pi/bar(pi))^4 = pi^8/Norm(pi)^4
    q = pi[0] ** 2 + pi[1] ** 2
    roots = []
    for e, h in words:
        assert 0 <= e <= bound and h in range(4)
        scale = q ** (4 * (bound - e))
        root = gm(gp(pi, 8 * e), gp((0, 1), h))
        roots.append((root[0] * scale, root[1] * scale))
    out = [(1, 0)]
    for root in roots:
        out.append((0, 0))
        for i in range(len(out) - 1, 0, -1):
            a, b = gm(root, out[i - 1])
            x, y = out[i]
            out[i] = (x - a, y - b)
    return tuple(out)


def euler_check(pi):
    panel = ((0, 0), (1, 2), (3, 1))
    labels_x, labels_y = collision(4, panel)
    a, b = (tuple(euler(r, pi, 12) for r in X) for X in (labels_x, labels_y))
    assert a != b
    obs = []
    for w in shifts(panel, 4):
        u, v = (euler(measure(r, w, 4), pi, 12) for r in (labels_x, labels_y))
        assert u == v and len(u) == 65 and u[-1] != (0, 0)
        obs.append(u)
    return {
        "norm": pi[0] ** 2 + pi[1] ** 2,
        "pi": pi,
        "degree": 64,
        "changed": [i for i in range(4) if a[i] != b[i]],
        "sha256": sha256(
            ",".join(hex(t) for row in (*a, *b, *obs) for z in row for t in z).encode()
        ).hexdigest(),
    }


def independent_placements(d, e):
    """Force an alias for every one of D (positive) second choices."""
    count = 2 * d + 2 * e - 2
    B = 3 * 2**count + 1
    powers = [B**i for i in range(count + 1)]
    f = [0, *powers[: 2 * d - 1]]
    g = [0, *powers[2 * d - 1 : count]]
    x = {i + j for i in f for j in g}
    obstruction = [any(y + t * k in x for y in x for t in (1, 2, 3)) for k in powers]
    assert obstruction == [True] * count + [False]
    return {
        "ranks": [d, e],
        "installed": count + 1,
        "base": B,
        "aliases": sum(obstruction),
    }


def run():
    x = cofactor()
    fails = [
        ((0, 0), (a, c), (b, d))
        for a, b, c, d in ((1, 3, 2, 1), (1, -1, 1, -1), (-2, -3, 2, 3))
    ]
    separation = []
    for d in range(3, 19):
        for P in [*fails, FIXED]:
            a, b = collision(d, P)
            assert all(len(v) == d * d for v in a)
        separation.append(
            [
                d,
                [
                    sum((Counter(X) - Counter(Y)).values())
                    for X, Y in zip(a, b, strict=True)
                ],
            ]
        )
    return {
        "three": FIXED,
        "slope_determinant": 17**2 - 17**4,
        "cofactors": x,
        "rank_two": sample_two(),
        "unrelated": unrelated(),
        "collisions": len(separation) * (1 + len(fails)),
        "changes_for_fixed": separation,
        "euler": [euler_check(pi) for pi in [(2, 1), (3, 2), (4, 1), (5, 2)]],
        "adaptive": [
            independent_placements(d, e)
            for d, e in [(1, 1), (1, 3), (2, 2), (3, 3), (4, 5)]
        ],
    }
