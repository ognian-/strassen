"""Integral triality. Vertex and edge orders and all group actions are explicit."""

import argparse
import json
from collections import Counter
from itertools import combinations, product
from math import gcd
from pathlib import Path

import numpy as np

from ..lvii_pilot.gln import triality as old
from .pencil import modrank


def dot(a, b):
    return sum(i * j for i, j in zip(a, b, strict=True))


def flip(x):
    return (*x[:3], -x[3])


def move(g, x):
    return old.orbit(flip(x) if g % 2 else x)[g // 2]


def spin(g, e):
    return tuple(move(g, x) for x in e)


def graph():
    roots = [x for x in product((-1, 0, 1), repeat=4) if dot(x, x) == 2]
    frame = [
        tuple(2 * s * (i == k) for i in range(4)) for k in range(4) for s in (-1, 1)
    ]
    index = {move(2 * k, x): k for x in frame for k in range(3)}
    assert len(index) == 24
    edges = sorted((x, y) for x in index for y in roots if dot(x, y) == 2)
    fixed = [x for x in roots if old.rotate(x) == x]
    assert len(fixed) == 6
    assert all(flip(x) == x for x in fixed)
    assert len(edges) == 144
    for r in roots:
        for i in range(3):
            x, y = [x for x, k in index.items() if k == i and dot(x, r) == 2]
            assert all(a + b == 2 * c for a, b, c in zip(x, y, r, strict=True))
    return roots, index, edges, fixed


def orbits(seq, action):
    unseen = set(seq)
    while unseen:
        x = min(unseen)
        part = {action(g, x) for g in range(6)}
        assert part <= unseen
        unseen -= part
        yield part


def join(parent, x, y):
    # Return whether this edge was selected for the forest.
    while x != parent[x]:
        x = parent[x]
    while y != parent[y]:
        y = parent[y]
    if x == y:
        return False
    parent[y] = x
    return True


def forest(vertices, edges, fixed, reverse):
    anchor = {x: x for x in fixed}
    order = edges[::-1] if reverse else edges
    tree = set()
    while len(anchor) < len(vertices):
        for e in order:
            u, v = e
            if (u in anchor) == (v in anchor):
                continue
            if u in anchor:
                u, v = v, u
            choices = {move(g, u): spin(g, e) for g in range(6)}
            if len(choices) != len({spin(g, e) for g in range(6)}):
                continue
            for x, w in choices.items():
                tree.add(w)
                anchor[x] = anchor[next(t for t in w if t != x)]
            break
        else:
            raise AssertionError(len(anchor))
    assert len(tree) == 42
    for g in range(6):
        assert {spin(g, e) for e in tree} == tree
    pieces = list(orbits(set(edges) - tree, spin))
    assert Counter(map(len, pieces)) == {3: 12, 6: 11}
    parent = {x: x for x in fixed}
    tree3 = []
    keep = []
    for group in pieces[:: (-1 if reverse else 1)]:
        if len(group) == 3:
            e = next(y for y in group if spin(1, y) == y)
            if join(parent, anchor[e[0]], anchor[e[1]]):
                tree3.append(e)
                continue
        else:
            e = min(group)
        keep.append((len(group), e))
    assert len(tree3) == 5
    return tree, tree3, sorted(keep)


def paths(vertices, edges, tree):
    """Integer cycles for each chord, oriented as the supplied edges."""
    pos = {e: k for k, e in enumerate(edges)}
    x = min(vertices)
    path = {x: np.zeros(len(edges), dtype=np.int64)}
    while len(path) < len(vertices):
        n = len(path)
        for u, v in sorted(tree):
            if (u in path) == (v in path):
                continue
            a, b = (u, v) if u in path else (v, u)
            path[b] = path[a].copy()
            path[b][pos[u, v]] += 1 if a == u else -1
        assert n < len(path)
    assert len(tree) == len(vertices) - 1

    def close(e):
        v = path[e[0]] - path[e[1]]
        v[pos[e]] += 1
        return v

    return close


def action(edges):
    E = {e: i for i, e in enumerate(edges)}
    return [np.argsort([E[spin(g, e)] for e in edges]) for g in range(6)]


def flux(F, edges, fixed):
    return np.array([[int(y == t) * F[x] for x, y in edges] for t in fixed])


def decomposition(reverse):
    roots, F, E, P = graph()
    V = roots + list(F)
    forest0, t, q = forest(V, E, P, reverse)
    cl = paths(V, E, forest0 | set(t))
    act = action(E)
    # First two differences from each tree orbit, then all others.
    cycles = [cl(spin(2 * k, e)) for e in t for k in (1, 2)]
    for count, e in q:
        c = cl(e)
        if count == 3:
            assert np.array_equal(c, c[act[1]])
        cycles.extend(c[act[g]] for g in range(0, 6, 6 // count))
    B = np.array(cycles).T
    chords = [E.index(spin(2 * k, e)) for e in t for k in (1, 2)]
    chords.extend(
        E.index(spin(g, e)) for length, e in q for g in range(0, 6, 6 // length)
    )
    assert len(set(chords)) == 97
    assert np.array_equal(np.tril(B[chords]), np.eye(97))
    assert set(chords) == set(range(144)) - {E.index(e) for e in forest0 | set(t)}
    bd = np.array([[int(v == y) - int(v == x) for x, y in E] for v in V])
    assert np.all(bd @ B == 0)
    # Rows with opposite orientation use the negated flux.
    L = flux(F, E, P)
    Z = B[act[2]]
    S = B[act[1]]
    assert np.all(L @ (B - Z) % 3 == 0)
    assert np.all(L @ (B + S) % 3 == 0)
    for j in range(0, 10, 2):
        u, v = B[:, j], B[:, j + 1]
        assert np.array_equal(Z[:, j], v - u)
        assert np.array_equal(Z[:, j + 1], -u)
        assert np.array_equal(S[:, j], v)
    H = L @ B[:, :10:2]
    assert np.all(H.sum(axis=0) % 3 == 0)
    for omit in range(6):
        assert modrank(np.delete(H, omit, axis=0), 3) == 5
    diffs = H[1:] - H[0]
    assert modrank(diffs, 3) == 4
    assert modrank(B - Z, 3) == 63
    assert modrank(np.hstack((B - Z, B - S)), 3) == 79
    return {
        "bases": [list(e) for e in t],
        "residue": (H % 3).tolist(),
        "free": [list(e) for n, e in q if n == 6],
        "three": [list(e) for n, e in q if n == 3],
    }


def projected():
    roots, F, _edges, P = graph()
    # Actual numerators in basis (e1+e2, e1+e3) with common denominator three.
    points = Counter()
    for x in roots:
        a, b, c, d = tuple(map(sum, zip(*old.orbit(x), strict=True)))
        assert a == b + c and d == 0
        points[b, c] += 1
    assert all((u * v + u**2 + v**2) * m == 9 for (u, v), m in points.items())
    idx = gcd(*(a * d - b * c for (a, b), (c, d) in combinations(points, 2)))
    assert idx == 3
    # Long simple root e2-e3, orthogonal orbit on the outer nodes.
    H = (0, 1, -1, 0)
    K = (1, -1, 0, 0)
    R = old.orbit(K)
    assert all(dot(x, y) == 0 for x, y in combinations(R, 2))
    universe = sorted(roots + list(F))

    def reflection(x, seq):
        for v in seq:
            x = tuple(a - dot(x, v) * b for a, b in zip(x, v, strict=True))
        return x

    def act(seq):
        Z = [reflection(x, seq) for x in universe]
        for x, y in zip(universe, Z, strict=True):
            for g in range(6):
                assert reflection(move(g, x), seq) == move(g, y)
            if x in F:
                assert F[x] == F[y]
        return tuple(universe.index(x) for x in Z)

    maps = [act([H]), act(R)]
    G = {tuple(range(len(universe)))}
    todo = list(G)
    while todo:
        t = todo.pop()
        for y in maps:
            h = tuple(t[i] for i in y)
            if h not in G:
                G.add(h)
                todo.append(h)
    assert len(G) == 12
    perm = sorted(
        {tuple(P.index(universe[g[universe.index(x)]]) for x in P) for g in G}
    )
    assert len(perm) == 12 and len({r[0] for r in perm}) == 6
    return {
        "roots": [[*v, m] for v, m in sorted(points.items())],
        "fixed": P,
        "weyl": perm,
    }


def lift_observer():
    import sympy as sp
    from sympy.matrices.normalforms import smith_normal_form

    def smith(M):
        return [
            abs(int(x))
            for x in smith_normal_form(sp.Matrix(M.tolist()), domain=sp.ZZ).diagonal()
        ]

    A, G = np.array(old.columns(), dtype=np.int64)
    X = np.vstack([np.ones(6, dtype=np.int64), A, G])
    M = (G[:, ::2] - G[:, 1::2]) // 16
    assert np.array_equal((A[1] + 2 * A[2]) % 3, [0, 0, 1, 1, 2, 2])
    assert np.all((G[1] + 2 * G[2]) % 3 == 1)
    assert smith(M) == [1, 3, 0]
    assert modrank(X, 3) == 4
    products = np.unique(np.array([a * g for a in A for g in G if any(a * g)]), axis=0)
    assert len(products) == 9
    assert all(modrank(np.vstack((X, q)), 3) == 5 for q in products)
    pairs = []
    for i, j in combinations(range(len(products)), 2):
        ok = modrank(np.vstack([X, products[i], products[j]]), 3) == 6
        assert ok == (
            np.flatnonzero(products[i])[0] // 2 != np.flatnonzero(products[j])[0] // 2
        )
        if ok:
            pairs.append([i, j])
    # Six marked rows generate table functions under pointwise multiplication.
    W = np.vstack((X, products))
    for Y in [X, W]:
        assert modrank(Y, 5) == (5 if Y is X else 6)
    assert smith(W) == [1, 4, 4, 16, 16, 64]
    D = np.array([[int(k == j) for k in range(3)] for j in range(3)])
    # Reflection on pair differences negates and exchanges columns 1,2.
    t = np.array([0, 1, -1])
    assert np.all(M @ t % 3 == 0)
    assert np.array_equal(-D[[0, 2, 1]] @ t, t)
    assert np.all((np.roll(t, 1) - t) % 3 == 2)
    return {
        "linear": smith(X),
        "mixed": smith(W),
        "M": M.tolist(),
        "products": products.tolist(),
        "pairs": pairs,
    }


def run():
    return {
        "contractions": [decomposition(r) for r in (False, True)],
        "projection": projected(),
        "lifts": lift_observer(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
