"""Equality of forward budgets under partial disclosure of the previous centre."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, pairwise, product

from ..liv_pilot.shells import panel


def elements(x):
    while x:
        a = x & -x
        yield a.bit_length() - 1
        x ^= a


def mask(indices):
    x = 0
    for j in indices:
        x |= 1 << j
    return x


def rep(parts):
    return [[i + 1 for i in elements(H)] for H in parts]


def digit(word):
    assert len(word) == 32
    return tuple(
        mask(i for i, s in enumerate(word) if s == c) for c in sorted(set(word))
    )


def log_digest(v):
    return sha256(repr(v).encode("ascii")).hexdigest()


@cache
def rows(ordered):
    return tuple(tuple(mask(j - 1 for j in P) for P in G) for G in panel(ordered))


def transpose(row):
    return tuple(mask(i for i, h in enumerate(row) if h >> j & 1) for j in range(32))


def check(parts):
    assert all(H > 0 for H in parts)
    assert sum(H.bit_count() for H in parts) == 32
    assert sum(parts) == 2**32 - 1
    assert all(not x & y for x, y in combinations(parts, 2))


def incidence(P, H):
    # G records conflicts of destinations. Always include a loop.
    G = [0] * 32
    for i in elements(H):
        R = P[i]
        for j in elements(R):
            G[j] |= R
    return tuple(G)


def cliques(G):
    # Maximal cliques on non-isolated vertices, including singleton rows.
    def walk(C, P, X):
        if not P:
            if not X:
                yield C
            return
        pivot = max(elements(P | X), key=lambda j: (P & G[j]).bit_count())
        for j in elements(P & (~G[pivot] | (1 << pivot))):
            a = 1 << j
            P ^= a
            yield from walk(C | a, P & G[j], X & G[j])
            X |= a

    s = mask(j for j, w in enumerate(G) if w)
    if s:
        yield from walk(0, s, 0)


def eliminate(G):
    active = mask(i for i, g in enumerate(G) if g)
    proof = []
    while active:
        for i in elements(active):
            U = active & G[i]
            if all(U & G[j] == U for j in elements(U)):
                active ^= 1 << i
                proof.append((i, U))
                break
        else:
            return None
    return tuple(proof)


def clique_prices(parts, P):
    # A perfect elimination order whose every charged clique lies in a public
    # list from the same part. This gives a greedy colouring for every weight.
    result = []
    for H in parts:
        proof = eliminate(incidence(P, H))
        assert proof is not None
        order = []
        for j, U in proof:
            i = next(i for i in elements(H) if U & P[i] == U)
            order.append((j + 1, i + 1))
        result.append(order)
    return result


@cache
def triples(ordered, mode):
    # A legal pair from a row marks an edge. If the third edge is also
    # present, a missing common row can force an extra name.
    result = {}
    for r, P in enumerate(rows(ordered), 1):
        if mode == "common":
            Z = transpose(P)
            for x, y, z in combinations(range(32), 3):
                a, b, c = Z[x], Z[y], Z[z]
                if a & b & c:
                    continue
                for i, j, k in product(
                    elements(a & b), elements(a & c), elements(b & c)
                ):
                    result.setdefault(mask((i, j, k)), (r, x + 1, y + 1, z + 1))
        else:
            assert mode in ("interval", "arbitrary")
            for i, j, k in combinations(range(32), 3):
                a, b, c = P[i], P[j], P[k]
                u, v, w = a & b, b & c, a & c
                if mode == "interval":
                    w &= ~b
                if u and v and w:
                    result.setdefault(
                        mask((i, j, k)),
                        (r, *[next(elements(t)) + 1 for t in (u, v, w)]),
                    )
    return result


def independent(T, V):
    bad = [[0] * 32 for i in range(32)]
    for h in T:
        i, j, k = elements(h)
        bad[i][j] |= 1 << k

    def visit(H, W):
        yield H
        while W:
            a = W & -W
            W ^= a
            x = W
            j = a.bit_length() - 1
            for i in elements(H):
                x &= ~bad[i][j]
            yield from visit(H | a, x)

    yield from visit(0, V)


def refuse(edges, k, V=2**32 - 1):
    """Enumerate colourings in a fixed order up to first-use symmetry."""
    assert k > 0
    F = tuple(sorted(h for h in edges if h & V == h))
    assert F and all(F)
    deg = Counter(j for h in F for j in elements(h))
    order = []
    used = 0
    while len(order) < len(deg):
        # Front-load edges whose earlier vertices are already in the order.
        scores = Counter()
        for h in F:
            for j in elements(h & ~used):
                scores[j] += 4 ** ((h & used).bit_count())
        x = max(scores, key=lambda j: (scores[j], deg[j], -j))
        used |= 1 << x
        order.append(x)
    done = 0
    fire = []
    for j in order:
        bit = 1 << j
        fire.append([h ^ bit for h in F if h & ~done == bit])
        done |= bit
    assert sum(map(len, fire)) == len(F)
    profile = Counter()
    classes = [0] * k

    def visit(z, active):
        if z == len(order):
            raise AssertionError(("colourable", classes))
        profile[z] += 1
        h = 1 << order[z]
        for i in range(min(k, active + 1)):
            a = classes[i]
            if any(a & b == b for b in fire[z]):
                continue
            classes[i] = a | h
            visit(z + 1, max(active, i + 1))
            classes[i] = a

    visit(0, 0)
    return {
        "edges": len(F),
        "order": [i + 1 for i in order],
        "nodes": [profile[i] for i in range(len(order))],
    }


def grouping(P, H, mode):
    # For interval eligibility, consecutive centres in each destination
    # column must belong to a forest. For unrestricted subsets use all pairs.
    G = {i: set() for i in elements(H)}
    for a in transpose(P):
        L = list(elements(a & H))
        pairs = combinations(L, 2) if mode == "arbitrary" else pairwise(L)
        for i, j in pairs:
            G[i].add(j)
            G[j].add(i)
    return G


def test_graph(G, mode):
    colours = {}
    parent = {}
    for x in G:
        if x in colours:
            continue
        parent[x] = -1
        colours[x] = 0
        todo = [x]
        while todo:
            a = todo.pop()
            for b in sorted(G[a]):
                if b == parent[a]:
                    continue
                if b in colours:
                    if mode == "interval" or colours[a] == colours[b]:
                        return None
                    continue
                parent[b] = a
                colours[b] = 1 - colours[a]
                todo.append(b)
    if mode == "interval":
        return [(i + 1, parent[i] + 1) for i in sorted(parent)]
    return [i + 1 for i in sorted(colours) if colours[i]]


@cache
def linear(k):
    # Row spaces modulo choice of basis. Store one representative basis.
    spaces = {}
    for B in combinations(range(1, 32), k):
        h = [0] * (1 << k)
        for i in range(32):
            c = sum((((i & a).bit_count() & 1) << j) for j, a in enumerate(B))
            h[c] |= 1 << i
        if not all(h):
            continue
        spaces.setdefault(h[0], (B, tuple(h)))
    return tuple(spaces.values())
