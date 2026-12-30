"""Fixed tests on six labels for the first-step filtration in crystal.md."""

from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb

import sympy as sp

from ...lv_pilot import interactions as old

# Use zero internally. Witness strings below display the labels 1 through 6.
T = tuple(map(frozenset, old.TRIPLES))
A = tuple(map(frozenset, old.PAIRS))
E = A[5:]
assert all(0 not in e for e in E)
V = frozenset(range(6))
CUT = tuple(T.index(t if 0 in t else V - t) for t in T)
assert tuple(t - {0} for t in T[:10]) == E
MASK = (1 << 10) - 1


def text(s):
    return "".join(str(i + 1) for i in sorted(s))


def code(a):
    return frozenset(int(c) - 1 for c in a)


def rows():
    return (
        sp.Matrix([[int(i in t) for t in T] for i in range(6)]),
        sp.Matrix([[int(a <= t) for t in T] for a in A]),
        sp.Matrix([[int(k == j) for k in CUT] for j in range(10)]),
        sp.Matrix([[old.offset(t, s) for t in old.TRIPLES] for s in range(6)]),
    )


def contractions(m, ids):
    return tuple(sum(int(m[i, j]) for j in ids) for i in range(m.rows))


def graph_rank(edges):
    """Rank over Q. A connected component loses one row iff bipartite."""
    neighbors = {i: set() for i in range(6)}
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    signs = {}
    r = 0
    for i in range(6):
        if i in signs:
            continue
        signs[i] = 1
        pending = [i]
        odd = False
        while pending:
            u = pending.pop()
            r += 1
            for v in neighbors[u]:
                if v not in signs:
                    signs[v] = -signs[u]
                    pending.append(v)
                elif signs[v] == signs[u]:
                    odd = True
        r -= int(not odd)
    return r


def incidence():
    from .crystal import reduced_rank_table

    _, rank, _ = reduced_rank_table()
    sets = []
    for mask in range(1 << 10):
        edges = [e for i, e in enumerate(E) if mask & (1 << i)]
        nullity = len(edges) - graph_rank(edges)
        assert nullity == 5 - rank[MASK ^ mask]
        sets.append(nullity)
    assert Counter(n for n in sets)[0] > 0
    return sets


def read_test(sets):
    def valid(taken):
        used = sum({1 << CUT[i] for i in taken})
        return len(taken) == 5 and used.bit_count() == 5 and sets[used ^ MASK] == 0

    return valid


def slope_certificate():
    s, d, w, b = rows()
    assert (
        s.rank() == 6
        and d.rank() == 15
        and w.rank() == 10
        and d.col_join(w).rank() == 15
    )
    all_pairs = sp.Matrix([[int(i in e) for e in A] for i in V])
    assert all_pairs * d == 2 * s
    assert (all_pairs.T * s).rank() == 6
    half = sp.Matrix([[int(a <= t or not a & t) for a in A] for t in T[:10]])
    assert half * d == sp.ones(10, 20) + 2 * w

    # The constant and opposite-root identities are verified on all columns.
    def delta(j, e):
        i, k = sorted((x - j) % 6 for x in e)
        z = (-11, -6, 4, 8, 16, 32)
        return z[i] + z[k] + 4 * 2**i + 16 * int((i, k) == (0, 1))

    u = sp.Matrix([[delta(j, e) for e in A] for j in range(6)])
    h = sp.Matrix(
        [[int(t == {(i + j) % 6 for i in (3, 4, 5)}) for t in T] for j in range(6)]
    )
    assert 2 * b == 32 * sp.ones(6, 20) + u * d + 32 * h
    g = sp.Matrix(
        [
            [
                int(all((i - j) % 6 < 3 for i in a) or all((i - j) % 6 >= 3 for i in a))
                for a in A
            ]
            for j in range(3)
        ]
    )
    c = u[:3, :] + u[3:, :] + 16 * g
    assert 2 * (b[:3, :] + b[3:, :]) == 48 * sp.ones(3, 20) + c * d
    assert d.col_join(b).rank() == 18
    lift = sp.ones(1, 15).col_join(c)
    cols = [A.index(code(a)) for a in ("12", "13", "16", "36")]
    minor = int(lift[:, cols].det())
    assert abs(minor) == 31720
    # Same six singleton marginals and offsets, one inequality fails.
    signed = ["12", "23", "34", "45", "56", "16"]
    v = sp.Matrix(
        [sum((-1) ** i for i, a in enumerate(signed) if code(a) <= t) for t in T]
    )
    z = sp.Matrix([int(3 in t) - int(0 in t) for t in T]).multiply_elementwise(
        sp.Matrix(
            [(int(1 in t) - int(4 in t)) * (int(2 in t) - int(5 in t)) for t in T]
        )
    )
    alt = sp.Matrix([1, -1] * 3)
    assert b * v == 56 * alt and b * z == 16 * alt and s * v == s * z == sp.zeros(6, 1)
    ref = sp.Matrix(
        [
            sp.Rational(1, 2) if t in (code("124"), code("356")) else sp.Rational(2, 9)
            for t in T
        ]
    )
    other = ref + (2 * v - 7 * z) / 100
    assert min(other) > 0 and sum(other) == 5
    k = T.index(code("124"))
    assert (w * other)[k] == sp.Rational(26, 25) and (w * ref)[k] == 1
    assert b * ref == b * other and s * ref == s * other
    return {
        "ranks": [s.rank(), d.rank(), w.rank(), d.col_join(b).rank()],
        "lift": lift[:, cols].T.tolist(),
        "minor": minor,
        "rational": {
            "units_900": [int(x * 900) for x in other],
            "denominator": 900,
            "old": str((w * ref)[k]),
            "new": str((w * other)[k]),
        },
    }


FIXED = (
    ("pair", "12 13", "134 135 245 356 346", "124 125 345 356 346"),
    ("pair", "12 34", "134 234 456 125 135", "123 124 456 125 135"),
    ("singleton", "12 14 23 34", "123 124 126 145 235", "123 124 125 126 345"),
    ("singleton", "12 16 23 34 45 56", "123 124 136 145 235", "123 124 125 134 356"),
    ("singleton", "12 13 14 15 23 45", "124 125 145 234 235", "123 124 125 245 345"),
    ("singleton", "12 13 14 23 45 46 56", "123 126 135 245 346", "124 134 156 235 236"),
    ("offset", "1 2", "124 135 235 236 456", "123 135 245 246 356"),
    ("offset", "1 3", "123 125 126 134 246", "123 124 125 126 346"),
    ("offset", "1 4", "124 125 126 135 236", "123 125 126 135 246"),
)


def fixed(ok):
    s, d, _, b = rows()
    out = []
    for model, omitted, l, r in FIXED:
        a, c = [tuple(T.index(code(t)) for t in side.split()) for side in (l, r)]
        assert len(set(a)) == len(set(c)) == 5 and ok(a) and not ok(c)
        if model != "pair":
            assert contractions(s, a) == contractions(s, c)
        mat, keys = (
            (b, tuple(str(i + 1) for i in range(6)))
            if model == "offset"
            else (d, tuple(map(text, A)))
        )
        x = contractions(mat, a)
        y = contractions(mat, c)
        gap = {str(k): u - v for k, u, v in zip(keys, x, y, strict=True) if u != v}
        assert set(gap) == set(omitted.split())
        out.append({"model": model, "admitted": l, "rejected": r, "gap": gap})
    return out


def all_profiles(ok):
    # Base 8 is carry-free for each of the fifteen pair marginals.
    lookup = [
        (
            sum(1 << (3 * i) for i, q in enumerate(A) if q <= t),
            *(old.offset(sorted(t), r) for r in range(6)),
        )
        for t in T
    ]
    out = {}
    for binary, choice in (
        (True, combinations),
        (False, combinations_with_replacement),
    ):
        seen = {}
        sizes = Counter()
        good = 0
        for profile in choice(range(20), 5):
            readings = tuple(map(sum, zip(*(lookup[x] for x in profile), strict=True)))
            accepted = ok(profile)
            good += accepted
            key = readings[2:]
            expected = (*readings[:2], accepted)
            assert seen.setdefault(key, expected) == expected
            sizes[key] += 1
        assert good == 5184 and sizes.total() == (15504 if binary else 42504)
        assert len(sizes) == (15480 if binary else 42464)
        out["binary" if binary else "integral"] = {
            "profiles": sizes.total(),
            "admitted": good,
            "offset_words": len(sizes),
            "multiplicity": dict(Counter(sizes.values())),
        }
    return out


def graph_catalog():
    # Exact check of the minimal dependencies for the six singletons.
    small = []
    by_size = Counter()
    for k in range(8):
        for graph in combinations(A, k):
            if graph_rank(graph) == k:
                by_size[k] += 1
            elif all(graph_rank(graph[:j] + graph[j + 1 :]) == k - 1 for j in range(k)):
                small.append(graph)
    types = Counter(
        (len(g), "".join(map(str, sorted(sum(i in a for a in g) for i in V))))
        for g in small
    )
    assert len(types) == 4 and max(by_size) == 6
    return {
        "independent": dict(by_size),
        "circuits": {f"{n}/{t}": c for (n, t), c in types.items()},
    }


def run():
    r = incidence()
    ok = read_test(r)
    data = slope_certificate()
    data["lift"] = [list(map(int, t)) for t in data["lift"]]
    return {
        "map": data,
        "nullity": dict(Counter(r)),
        "fixed": fixed(ok),
        "panels": graph_catalog(),
        "integer_domains": all_profiles(ok),
        "smallest_support": {
            i: i * (6 - i) + comb(i, 2) - i * i // 4 for i in range(2, 7)
        },
    }
