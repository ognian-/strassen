"""Exact integer prices as the arity and the legal based tuples change."""

from collections import Counter
from itertools import combinations_with_replacement, product
from math import factorial, gcd, prod

import numpy as np

from . import integral as i
from . import marked_order as m
from . import parity as p
from . import selectors as s


def frames():
    return [
        (p.rep(k, e, p.V), p.rep(k, e, p.W), p.rep(k, e, p.B[r]))
        for k, r, e in s.POINTS
    ]


def angles():
    F = np.array(frames(), dtype=np.int32)
    assert np.all(F[:, 2, :] % 4 == 0)
    basis = list(i.weights())
    ab = {i.key(x): n for n, x in enumerate(basis)}
    c = [x for x in product(range(2), repeat=4) if not sum(x) % 2]
    ci = {x: n for n, x in enumerate(c)}
    ops = np.array([[ab[i.key(u)] for u in i.action(x)] for x in basis], dtype=np.int32)
    cop = np.array(
        [[ci[tuple(t % 2 for t in u)] for u in i.action(x)] for x in c], dtype=np.int32
    )
    X, Y, Z = [np.array(W) @ F[:, j].T for j, W in enumerate([basis, basis, c])]
    assert np.all(X % 2 == 0) and np.all(Y % 2 == 0)
    co = np.array((1, 0, -1, 0), dtype=np.int16)
    owner = np.full(256 * 256 * 8, -1, dtype=np.int32)
    vals = []
    for u in range(len(owner)):
        if owner[u] >= 0:
            continue
        a, b, d = ops[u // 2048], ops[(u // 8) % 256], cop[u % 8]
        orbit = (a * 256 + b) * 8 + d
        owner[orbit] = len(vals)
        v = co[((X[a] + Y[b] + Z[d]) // 2) % 4].sum(axis=0)
        vals.append(tuple(map(int, v)))
    return ab, ci, owner, vals


def lifts():
    ls = [
        z
        for z in product(range(8), range(8), range(2))
        if z <= ((-z[0]) % 8, (-z[1]) % 8, z[2])
    ]
    assert len(ls) == 68
    for z in combinations_with_replacement(ls, 4):
        a, b, d = zip(*z, strict=True)
        if sum(a) % 2 or sum(b) % 2 or sum(d) % 2:
            continue
        h = Counter(z)
        zero = h[(0, 0, 0)]
        stab = prod(factorial(k) for k in h.values()) << max(zero - 1, 0)
        yield a, b, d, stab
        if not zero:
            # Reverse the complete first column. The third weight is stored modulo two.
            yield (-a[0], *a[1:]), (-b[0], *b[1:]), d, stab


def table():
    ab, ci, owner, vals = angles()
    D = set()
    hist = Counter()
    for a, b, w, q in lifts():
        j = owner[(ab[i.key(a)] * 256 + ab[i.key(b)]) * 8 + ci[w]]
        if (j, q) not in hist:
            v = vals[j]
            assert all(x % q == 0 for x in v)
            row = tuple(x // q for x in v)
            D.add(row)
        hist[j, q] += 1
    return D, hist, len(vals)


def act(triple, code):
    a, b, c = code
    return tuple((a * h + b * j + c * l) % 8 for h, j, l in zip(*triple))


def plus(a, b):
    return tuple((u + v) % m for u, v, m in zip(a, b, [4, 4, 2]))


def power(x, n):
    return tuple((n * u) % m for u, m in zip(x, [4, 4, 2]))


def span(a, b):
    return frozenset(
        plus(power(a, i), power(b, j)) for i, j in product(range(4), repeat=2)
    )


U = tuple(product(range(4), range(4), range(2)))


def odd_tables(ang):
    # For each reduced key the largest stabilizer gives a divisor of every orbit size.
    ab = list(i.weights())
    x = {i.key(a): j for j, a in enumerate(ab)}
    ids = np.array([[x[i.key(m.act(g, a))] for g in m.central()] for a in ab])
    G = {}
    for a in product(range(-4, 5), repeat=4):
        if sum(a) % 2:
            continue
        z = x[i.key(a)]
        G[z] = max(G.get(z, 0), sum(m.act(g, a) == a for g in m.central()))
    B = np.array([G[j] for j in range(len(ab))], dtype=np.int16)
    out = []
    for label in ang:
        D = np.array(label)
        M = np.array(ab) @ D.T
        assert (M % 2 == 0).all()
        z = np.array([1, 0, -1, 0], dtype=np.int16)[((M // 2) % 4)[ids, :]].sum(axis=1)
        assert (z % B[:, None] == 0).all()
        out.append(set(map(tuple, (z // B[:, None]).tolist())))
    return out


def maxpairs():
    hits = {}
    for a, b in product(U, repeat=2):
        hits.setdefault(span(a, b), (a, b))
    return [(a, b) for S, (a, b) in hits.items() if not any(S < T for T in hits)]


def even_tables():
    # all true weight pairs represented efficiently in the W-coinvariants
    W = list(i.weights())
    ids = {i.key(x): n for n, x in enumerate(W)}
    ops = np.array([[ids[i.key(u)] for u in i.action(x)] for x in W])
    own = np.full(65536, -1, dtype=int)
    d = []
    for z in range(len(own)):
        if own[z] >= 0:
            continue
        C = np.unique(256 * ops[z // 256] + ops[z % 256])
        own[C] = len(d)
        d.append(len(C))
    step = np.zeros(len(d), dtype=np.int64)
    for a, b, n in i.normal_forms():
        j = own[256 * ids[i.key(a)] + ids[i.key(b)]]
        assert n % d[j] == 0
        step[j] = gcd(step[j], n // d[j])
    assert step.min() > 0
    idx = own.argsort()
    seg = np.cumsum([0] + d)[:-1]
    E = {}
    for u in U:
        L = np.array([act(t, u) for t in frames()])
        G = np.array(W) @ L.T
        assert not (G % 2).any()
        E[u] = (G // 2 % 4).astype(np.int8)
    M = maxpairs()
    assert len(M) == 16
    out = {}
    for a, b in M:
        y = np.array([1, 0, -1, 0], dtype=np.int16)[
            (E[a][idx // 256] + E[b][idx % 256]) % 4
        ]
        z = np.add.reduceat(y, seg, axis=0) * step[:, None]
        out[a, b] = set(map(tuple, z.tolist()))
    return out


def assigned():
    return [(x, m.w(x), b) for x, b in m.normalized()]


def commuting():
    angles = [(act(row, (2, 2, 0)), row[-1]) for row in assigned()]
    assert all(v % 4 == 0 for x, b in angles for v in x + b)
    signs = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]
    values = set()
    for cols in product(signs, repeat=4):
        a, b = zip(*cols, strict=True)
        if sum(a) % 2 or sum(b) % 2:
            continue
        O = m.orbit(a, b)
        values.add(m.evaluate(O, angles))
    return values


def choices():
    even = even_tables()
    F = assigned()
    odd = odd_tables([[act(row, u) for row in F] for u in U])
    return even, dict(zip(U, odd, strict=True))


def union(rows):
    return set().union(*rows)


def run():
    T, h, w = table()
    assert len(T) == 319 and w == 4500 and sum(h.values()) == 237268
    A = s.basis(T)
    assert s.close(T) == A
    even, odd = choices()
    E = union(even.values())
    P = union(odd.values())
    Z = commuting()
    # Different lifts of coincident sign characters can add redundant multiples.
    assert (len(E), len(P)) == (203, 52), (len(E), len(P), len(Z))
    W = s.close(T | Z)
    assert W == s.close(T | odd[2, 2, 0] | odd[0, 0, 1] | odd[2, 2, 1])
    R = m.formulas(m.normalized())[0]
    F = s.close(E | P)
    B = s.close(T | P)
    assert B == s.close([*s.rows(F), *s.rows(W)])
    permission = [
        ("toral_pairs", s.close(E)),
        ("quarter_pairs", s.close(P)),
        ("all_triples", F),
        ("toral", A),
        ("commuting", W),
        ("combined", B),
        ("all", R),
    ]
    profiles = {}
    for name, Y in permission:
        rec = s.profile(Y)
        coeff = R.inv() * Y
        assert all(v.is_Integer for v in coeff)
        rec["inside_full"] = s.w.smith(coeff)
        profiles[name] = rec
    assert [v["cost"] for v in profiles.values()] == [512, 512, 256, 256, 256, 256, 64]
    return {
        "profiles": profiles,
        "candidate_counts": [len(E), len(P), len(Z)],
        "maximal_toral_pairs": list(even),
        "torsion": {
            "full_weight_orbits_mod_period": w,
            "different_stabilizers": len(h),
            "lifts": sum(h.values()),
            "tables": len(T),
        },
        "triple_basis": s.rows(F),
        "commuting_basis": s.rows(W),
        "combined_basis": s.rows(B),
    }
