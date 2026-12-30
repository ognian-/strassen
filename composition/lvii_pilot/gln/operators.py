"""Integral actions on the marked genus-five parameter table, over Z at 2."""

from collections import Counter
from functools import reduce
from itertools import combinations, product
from operator import xor

from sympy import Matrix, diag, eye

from . import marked_order as m
from . import selectors as s


def char(a):
    # sign exponents x, x+v, orientation
    out = []
    for _, c, t in s.POINTS:
        v, x = c >> 1, (c & 1) ^ (t & (c >> 1))
        bits = 4 * t + 2 * (x ^ v) + x
        out.append((-1) ** ((a & bits).bit_count()))
    return tuple(out)


def row(j, a=0, w=1):
    return tuple(
        w * int(i == j) * z for (i, _, _), z in zip(s.POINTS, char(a), strict=True)
    )


def orders():
    base = [s.ONE, row(0, w=4), row(1, w=4)]
    base.extend(
        row(j, a, 4 if a == 3 else 8) for j, a in product(range(3), range(1, 8))
    )
    large = [row(j, a, 1 << a.bit_count()) for j, a in product(range(3), range(8))]
    return Matrix(base).T, Matrix(large).T


def integral(X):
    return all(z.q == 1 for z in X)


def symmetries():
    def perm(f):
        return eye(24)[:, [s.POINTS.index(f(*p)) for p in s.POINTS]]

    return (
        perm(lambda j, c, t: ((j + 1) % 3, c, t)),
        perm(lambda j, c, t: ((-j) % 3, c, t ^ 1)),
        perm(lambda j, c, t: (j, c ^ (c >> 1), t ^ 1)),
    )


def reduce_vector(v):
    assert integral(v)
    return sum((int(x) % 2) << i for i, x in enumerate(v))


def independent(values):
    pivots = {}
    for v in values:
        while v:
            a = v.bit_length()
            if a in pivots:
                v ^= pivots[a]
            else:
                pivots[a] = v
                break
    return tuple(pivots.values())


def kernel(columns):
    pivots = {}
    basis = []
    for i, v in enumerate(columns):
        mask = 1 << i
        while v:
            a = v.bit_length()
            if a in pivots:
                x, c = pivots[a]
                v ^= x
                mask ^= c
            else:
                pivots[a] = (v, mask)
                break
        if not v:
            basis.append(mask)
    return basis


def lin(cols, x):
    return reduce(xor, (v for j, v in enumerate(cols) if (x >> j) & 1), 0)


def span(cols):
    space = [0]
    for v in cols:
        space.extend([x ^ v for x in space])
    return space


def mods(H):
    z, t, i = (H.inv() * g * H for g in symmetries())
    assert integral(z) and integral(t) and integral(i)
    for X in z, t, i:
        assert all(int(x) % 2 == 0 for x in X[0, 1:])

    def cols(X):
        return [reduce_vector(X[1:, b]) for b in range(1, 24)]

    assert cols(i) == [1 << a for a in range(23)]
    return cols(z), cols(t)


def split(H):
    z, t = mods(H)
    basis = [1 << i for i in range(23)]
    p = [u ^ lin(z, u) ^ lin(z, lin(z, u)) for u in basis]
    fixed = kernel([u ^ lin(t, u) for u in basis])
    A = independent(lin(p, x) for x in fixed)
    B = independent(x ^ lin(p, x) for x in fixed)
    assert (len(A), len(B)) == (5, 8)
    minimal = [(a,) for a in span(A) if a]
    minimal.extend((b, lin(z, b)) for b in span(B) if b)
    all_points = set()
    for space in minimal:
        sub = set(span(space))
        assert not all_points & sub
        assert len(sub) == 2 ** len(space)
        assert all(lin(z, x) in sub and lin(t, x) in sub for x in sub)
        all_points.update(sub - {0})
    c = 64 * H.inv()
    labels = [reduce_vector(c[:, a]) >> 1 for a in range(24)]
    w = labels[::8]
    assert labels == [w[j // 8] for j in range(24)]
    assert not all_points.intersection(w)
    assert all(lin(p, x) == reduce(xor, w) for x in w)
    return A, B, minimal, w, independent(p), t


def intersection_full(H):
    # Full row × column indicators with integral values.
    cells = Matrix(
        [
            [int(j == a and min(c, 2) == b) for j, c, _ in s.POINTS]
            for a, b in product(range(3), repeat=2)
        ]
    ).T
    # Compare O_D ⊗ O_A with the saturated intersection in the full order.
    ordinary = Matrix(
        [
            [
                w * y * int(j == a or a < 0) * int(min(c, 2) == b or b < 0)
                for j, c, _ in s.POINTS
            ]
            for a, w in [(-1, 1), (0, 4), (1, 4)]
            for b, y in [(-1, 1), (1, 32), (2, 8)]
        ]
    ).T
    enlarged = ordinary.copy()
    for j in [4, 5, 7, 8]:
        enlarged[:, j] = ordinary[:, j] / 4
    basis = H.inv() * enlarged
    assert integral(basis) and basis.rank() == 9
    assert s.w.smith(basis) == [1] * 9
    assert s.w.smith(H.inv() * ordinary) == [1] * 5 + [4] * 4
    assert cells.row_join(enlarged).rank() == 9
    return enlarged, ordinary


def actions(H, L, smaller):
    # The multiplication matrices on L dual are the transposes of these.
    inv = L.inv()
    cols = []
    for a in range(1, 24):
        D = diag(*H[:, a])
        C = inv * D * L
        assert integral(C)
        cols.append(reduce_vector(C.T))
    return [len(independent(lin(cols, x) for x in test)) for test in smaller]


def gauss(n, k, q=2):
    if k < 0 or k > n:
        return 0
    x = y = 1
    for i in range(k):
        x *= q ** (n - i) - 1
        y *= q ** (k - i) - 1
    assert x % y == 0
    return x // y


def nil(h, b, q=2):
    counts = Counter()
    for a in range(b + 1):
        for c in range(a, h + 1):
            counts[a + c] += (
                gauss(b, a, q) * gauss(h - a, c - a, q) * q ** (a * (h - c))
            )
    return counts


def polynomial(h, b, n, q=2, shift=0):
    out = [0] * (h + b + 2 * n + shift + 1)
    for d, count in nil(h, b, q).items():
        for j in range(n + 1):
            out[shift + d + 2 * j] += count * gauss(n, j, q)
    return out


def spaces(n):
    """Row-reduced bases, one per binary subspace."""
    for k in range(n + 1):
        for pivots in combinations(range(n), k):
            free = [
                (i, j)
                for i, a in enumerate(pivots)
                for j in range(a + 1, n)
                if j not in pivots
            ]
            for mask in range(1 << len(free)):
                R = [1 << a for a in pivots]
                for b, (i, j) in enumerate(free):
                    if (mask >> b) & 1:
                        R[i] |= 1 << j
                yield R


def count_fixed(F, t, y):
    # Exhaustive verification on the seven-dimensional z-fixed subspace.
    assert len(F) == 7
    states = span(F)
    rev = {v: i for i, v in enumerate(states)}
    assert len(rev) == 128
    trans = [rev[lin(t, v)] for v in states]
    kept, priced = Counter(), Counter()
    checked = 0
    for U in spaces(7):
        checked += 1
        allU = span(U)
        if all(trans[x] in allU for x in U):
            kept[len(U)] += 1
            if rev[y] in allU:
                priced[len(U) - 1] += 1
    assert kept == nil(5, 2) and priced == nil(4, 2)
    return checked


def run():
    H, large = orders()
    assert s.basis(s.rows(H)) == m.formulas(m.normalized())[0]
    A, B, small, w, F, t = split(H)
    y = reduce(xor, w)
    assert (y,) in small
    assert len(small) == 286
    # The diagonal sum line adjoining one 32-weight point in each row.
    strict = s.basis(s.rows(H) + [tuple(32 * int(i % 8 == 0) for i in range(24))])
    enlarged, ordinary = intersection_full(H)
    # The intersection with the spherical tables still has full saturation.
    assert s.w.smith(strict.inv() * enlarged) == [1] * 9
    # The half-sum class has a nonzero orientation component on each row.
    assert all(y & (1 << (2 + 7 * j + 3)) for j in range(3))
    checks = []
    for L, idx in ((H, 100), (strict, 99), (large, 72)):
        assert integral(L.inv() * H)
        assert all(integral(L.inv() * g * L) for g in symmetries())
        assert s.close(s.rows(L)) == s.basis(s.rows(L))
        rec = s.profile(s.basis(s.rows(L)))
        assert rec["index"] == 2**idx and rec["prices"] == [64] * 24
        checks.append(
            {
                "index_log2": idx,
                "price": rec["cost"],
                "smith": rec["smith"],
                "ranks": actions(H, L, [A, B]),
            }
        )
    assert checks[0]["ranks"] == [5, 8] and checks[1]["ranks"] == [4, 8]
    total = polynomial(5, 2, 8)
    reduced = polynomial(4, 2, 7, shift=3)
    assert len(total) == len(reduced) == 24
    assert all(a >= b for a, b in zip(total, reduced, strict=True))
    assert total[:2] == [1, 31] and total[-1] == 1 and reduced[3] == 1
    return {
        "models": checks,
        "first_layer": total,
        "smaller_point_price": reduced,
        "unchanged": sum(total) - sum(reduced),
        "symmetry_rank_bases": [list(A), list(B)],
        "minimal_invariant": sorted(Counter(map(len, small)).items()),
        "spherical_smith": s.w.smith(H.inv() * ordinary),
        "point_classes": w,
        "invariant_sum": y,
        "enumerated_subspaces": count_fixed(F, t, y),
    }
