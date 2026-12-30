"""Two six-sets, primitive exterior squares and local agreement at two.

No finite group library is needed. The subgroup census takes one representative
per conjugacy orbit, then counts every conjugate. All coordinates are exact.
"""

from collections import Counter
from itertools import combinations, permutations

from . import segre as s
from .polar import chi

V = s.V
EDGES = s.EDGES
EVEN = tuple(x for x in range(64) if x.bit_count() % 2 == 0)
EXTERIOR = tuple(combinations(range(4), 2))


def mask(indices):
    return sum(1 << j for j in indices)


def act(g, x):
    return sum(1 << g[i] for i in V if (x >> i) & 1)


def point(x):
    """Quotient the even words by the full set, then read four coordinates."""
    assert x in EVEN
    if x & 16:
        x ^= 63
    return x & 15


def wedge(x, y):
    return sum(
        ((((x >> i) & (y >> j)) ^ ((x >> j) & (y >> i))) & 1) << a
        for a, (i, j) in enumerate(EXTERIOR)
    )


def pf(x):
    return sum((x >> i) & (x >> (5 - i)) & 1 for i in range(3)) % 2


def match(m):
    a, b, c = [point(mask(pair)) for pair in m]
    assert a ^ b == c
    return wedge(a, b)


def companion(g):
    def slot(m):
        return s.M.index(tuple(sorted(tuple(sorted((g[i], g[j]))) for i, j in s.M[m])))

    return tuple(s.P.index(tuple(sorted(slot(m) for m in p))) for p in s.P)


def primitive():
    # The alternating matrix in the four chosen coordinates is J-I, its own inverse.
    omega = 63
    assert pf(omega) == 1
    assert {point(x) for x in EVEN} == set(range(16))
    L = [match(m) for m in s.M]
    assert len(set(L)) == 15
    assert all(v in EVEN and pf(v) == 0 and v for v in L)
    images = {0: 0, 63: omega}
    for v, pair in zip(L, s.OUT, strict=True):
        images[mask(pair)] = v ^ omega
        images[63 ^ mask(pair)] = v
    assert set(images) == set(images.values()) == set(EVEN)
    assert all(pf(images[x]) == x.bit_count() // 2 % 2 for x in EVEN)
    assert all(images[x ^ y] == images[x] ^ images[y] for x in EVEN for y in EVEN)
    triple = {}
    for x in EVEN:
        a = [(x >> i) & 1 for i in V]
        a[0] -= sum(a)
        z = [sum(u * v for u, v in zip(row, a, strict=True)) for row in s.H]
        assert all(w % 2 == 0 for w in z)
        z = [w // 2 for w in z]
        assert sum(t * t for t in z) == 6 * sum(b * b for b in a)
        assert sum(t * t for t in z) % 8 == 4 * pf(images[x])
        triple[x] = mask(i for i, t in enumerate(z) if t % 2)
    assert len(set(triple.values())) == 32
    assert triple[63] == (1 << 20) - 1
    for i, pair in enumerate(s.OUT):
        old = mask(j for j, t in enumerate(s.Z) if t[i])
        assert triple[mask(pair)] == triple[63] ^ old
    return {
        "primitive_size": len(images),
        "pfaffian_zero": sum(pf(x) == 0 for x in EVEN),
        "image_matching": L,
        "generator_identities": len(L),
    }


def parts(g):
    seen = set()
    out = []
    for i in V:
        if i not in seen:
            k = 0
            j = i
            while j not in seen:
                seen.add(j)
                k += 1
                j = g[j]
            out.append(k)
    return tuple(sorted(out))


def polynomial(shape):
    a = 1
    for n in shape:
        a ^= a << n
    b = 0
    while a:
        assert a >= 4
        m = a.bit_length() - 3
        b ^= 1 << m
        a ^= 5 << m
    assert b in (17, 21, 27, 31)
    return (b >> 1) & 1, (b >> 2) & 1


def dim(gens):
    count = sum(all(point(act(g, x)) == point(x) for g in gens) for x in EVEN) // 2
    assert count in (1, 2, 4, 8, 16)
    return count.bit_length() - 1


def cycle_table():
    out = {}
    for g in permutations(V):
        h = companion(g)
        a, b = polynomial(parts(g))
        assert polynomial(parts(h)) == (b, a)
        key = "".join(map(str, parts(g)))
        row = {
            "outer": "".join(map(str, parts(h))),
            "a": a,
            "b": b,
            "fixed": [dim([g]), dim([h])],
        }
        assert out.setdefault(key, row) == row
    return out


def census():
    """Enumerate all subgroups up to simultaneous conjugation in S6."""
    perm = list(permutations(V))
    indexes = {a: i for i, a in enumerate(perm)}
    size = len(perm)
    vec = range(size)
    mul = [[indexes[tuple(a[i] for i in b)] for b in perm] for a in perm]
    inv = [a.index(0) for a in mul]
    # conj[g][h] is g h g^{-1}
    conj = [[mul[mul[g][h]][inv[g]] for h in vec] for g in vec]
    outer = [indexes[companion(g)] for g in perm]
    assert len(set(outer)) == size
    shape = [parts(g) for g in perm]

    def extend(H, g):
        ans = set(H)
        todo = list(H)
        while todo:
            b = mul[g][todo.pop()]
            if b not in ans:
                coset = [mul[h][b] for h in H]
                ans.update(coset)
                todo.extend(coset)
        return frozenset(ans)

    def orbit(H):
        return {frozenset(c[h] for h in H) for c in conj}

    subgroups = {frozenset([0])}
    reps = [(frozenset([0]), (), 1)]
    for H, gens, _ in reps:
        if len(H) == size:
            continue
        visited = set(H)
        for g in vec:
            if g in visited:
                continue
            visited.update(mul[h][g] for h in H)
            K = extend(H, g)
            if K not in subgroups:
                orbitK = orbit(K)
                assert not orbitK.intersection(subgroups)
                subgroups.update(orbitK)
                reps.append((K, gens + (g,), len(orbitK)))
    assert len(subgroups) == 1455 and len(reps) == 56
    v4s = [H for H in subgroups if len(H) == 4 and all(mul[g][g] == 0 for g in H)]
    assert len(v4s) == 165
    bad = (1, 1, 1, 1, 2), (2, 2, 2)
    exact = Counter()
    for H, gens, number in reps:
        yes = any(all(c[g] == outer[g] for g in gens) for c in conj)
        semisimple = len(H) % 3 != 0
        assert semisimple == all(
            polynomial(shape[g]) == polynomial(shape[outer[g]]) for g in H
        )
        cyclic = all(shape[g] == shape[outer[g]] for g in H)
        no_bad = all(shape[g] not in bad for g in H)
        assert cyclic == (semisimple and no_bad)
        assert yes == (cyclic and not any(J <= H for J in v4s))
        if not yes:
            if not semisimple:
                assert any(
                    polynomial(shape[g])[0] != polynomial(shape[outer[g]])[0] for g in H
                )
            elif not no_bad:
                assert any(dim([perm[g]]) != dim([perm[outer[g]]]) for g in H)
            else:
                J = next(J for J in v4s if J <= H)
                assert {
                    dim([perm[g] for g in A]) for A in (J, [outer[g] for g in J])
                } == {1, 2}
                assert len(H) in (4, 8)
        row = (
            "simultaneous"
            if yes
            else f"cyclic_only_{len(H)}"
            if cyclic
            else "semisimple_only"
            if semisimple
            else "distinct_semisimple"
        )
        exact[row] += number
    return {"all": len(subgroups), "orbits": len(reps), "counts": dict(exact)}


def example():
    # 5 and 29 have coprime odd discriminants and each splits in the other field.
    assert 29 % 5 == 4 and chi(5, 29) == 1
    assert 29 % 4 == 5 % 4 == 1
    H = [V, (1, 0, 2, 3, 5, 4), (0, 1, 3, 2, 5, 4), (1, 0, 3, 2, 4, 5)]
    # The common subgroups of order two agree after relabelling.
    opposite = [companion(g) for g in H]
    assert all(parts(g) == parts(h) for g, h in zip(H, opposite, strict=True))
    assert dim(H) == 2 and dim(opposite) == 1

    def f(t):
        return (t * t - 5) * (t * t - 29) * (t * t - 145)

    def g(t):
        return (t * t - 1) * (t**4 - 68 * t * t + 576)

    data = []
    for p in (13, 17, 19, 23, 31, 37, 41, 43, 47, 53, 59):
        # Exclude bad places for both curves. The quartic in the
        # second sextic is quadratic in t².
        assert (
            2 * 5 * 29 * 24 * 140 * 116 * 576 * (68**2 - 4 * 576) * (1 - 68 + 576)
        ) % p
        traces = [-1 - sum(chi(h(t), p) for t in range(p)) for h in (f, g)]
        assert traces[0] % 2 == traces[1] % 2 == 0
        data.append([p] + traces)

    # In the D8 example the splitting field comes from sqrt(1±8 sqrt(17)).
    assert 1087 == 64 * 17 - 1 and all(1087 % i for i in range(2, 33))
    assert 1087 % 8 == 7 and chi(2, 1087) == chi(17, 1087) == 1
    assert 17 % 8 == 1
    return {
        "rational_ranks": [dim(H), dim(opposite)],
        "traces": data,
        "D8_discriminant_classes": [17, -1087],
    }


def run():
    return {
        "exterior": primitive(),
        "cycles": cycle_table(),
        "subgroups": census(),
        "curves": example(),
    }
