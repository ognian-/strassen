"""LX. Seven folded flag components, determinant orientation and small controls."""

import itertools as it

import numpy as np
from sympy import Matrix, expand, symbols

from .lieorders import cd, emit, hist, normalize


def triples(X):
    return [frozenset(map(int, np.flatnonzero(x))) for x in X]


def flat(support):
    x, y, z = sorted(support)
    return tuple(sorted([x ^ y, x ^ z, y ^ z]))


def laws():
    # Build these flags directly from imaginary points and zero pairs.
    rows = np.array(
        [
            (0, *x)
            for x in it.product(range(3), repeat=7)
            if sum(a * a for a in x) in range(3, 29, 3)
        ]
    )
    X = np.unique(normalize(rows, 3), axis=0)
    assert len(X) == 364
    index = {tuple(x): i for i, x in enumerate(X)}
    T = cd(8)
    left = np.einsum("ni,ijk->nkj", X, T)
    zero = np.all(left @ X.T % 3 == 0, axis=1)
    assert np.array_equal(zero, zero.T) and np.diag(zero).all()
    pairs = np.column_stack(np.where(np.triu(zero, 1)))
    i, j = pairs.T
    z = normalize(X[i] + X[j], 3)
    w = normalize(X[i] - X[j], 3)
    planes = sorted(
        {
            tuple(sorted([a, b, index[tuple(c)], index[tuple(d)]]))
            for (a, b), c, d in zip(pairs.tolist(), z, w, strict=True)
        }
    )
    assert len(planes) == 364
    plane_index = {s: i for i, s in enumerate(planes)}
    supports = triples(X)
    reached = {i for i, sp in enumerate(supports) if len(sp) == 3}
    assoc = {i for i in reached if np.bitwise_xor.reduce(list(supports[i])) == 0}
    assert len(assoc) == 28
    clips = [set(s) & reached for s in planes]
    full = {k for k, s in enumerate(clips) if len(s) == 4}
    bridge = {k for k, s in enumerate(clips) if len(s) == 2}
    assert hist(map(len, clips)) == {"1": 224, "2": 112, "4": 28}
    edges = {}
    for k in sorted(bridge):
        (u,) = clips[k] & assoc
        (v,) = clips[k] - assoc
        (l,) = [t for t in full if v in clips[t]]
        assert (u, l) not in edges
        edges[u, l] = (k, v)
    assert {v for k, v in edges.values()} == reached - assoc
    group = {i: flat(supports[i]) for i in reached}
    blocks = []
    for f in sorted(set(group.values())):
        A = sorted(i for i in assoc if group[i] == f)
        B = sorted(j for j in full if any(group[i] == f for i in clips[j]))
        assert len(A) == len(B) == 4
        assert all((u, l) in edges for u, l in it.product(A, B))
        assert all(
            all(group[i] == f for i in clips[j])
            for j in range(len(clips))
            if any(group[i] == f for i in clips[j])
        )
        blocks.append({"flat": f, "assoc": A, "full": B})
    # Compare each block to the right-unit move graph even off the trace-zero section.
    allx = np.array(
        [v for v in it.product((-1, 0, 1), repeat=8) if sum(a * a for a in v) == 3]
    )
    signs = triples(allx)
    graph = {}
    R = T.transpose(1, 2, 0)
    for x, s in zip(allx, signs, strict=True):
        graph[tuple(x)] = [tuple(y) for y in R @ x]
    components = []
    todo = set(graph)
    while todo:
        base = min(todo)
        component = {base}
        q = [base]
        while q:
            for y in graph[q.pop()]:
                if y not in component:
                    component.add(y)
                    q.append(y)
        todo -= component
        f = {flat(frozenset(map(int, np.flatnonzero(x)))) for x in component}
        proj = normalize(np.array([x for x in component if not x[0]]), 3)
        assert len(f) == 1 and len(component) == 64
        assert {index[tuple(y)] for y in proj} == {i for i in reached if group[i] in f}
        components.append(next(iter(f)))
    assert len(set(components)) == len(components) == 7
    # Character signs preserve multiplication and orientation point -> plane.
    action = []
    for a in range(8):
        sign = np.array([(-1) ** ((a & i).bit_count()) for i in range(8)])
        assert np.array_equal(T * sign, T * sign[None, :, None] * sign[:, None, None])
        h = [index[tuple(y)] for y in normalize(X * sign, 3)]
        g = [plane_index[tuple(sorted(h[i] for i in s))] for s in planes]
        assert all(
            edges[h[i], g[j]] == (g[k], h[l]) for (i, j), (k, l) in edges.items()
        )
        local = []
        for block in blocks:
            A, B = block["assoc"], block["full"]
            assert set(A) == {h[i] for i in A} and set(B) == {g[i] for i in B}
            local.append(
                (sum(i == h[i] for i in A) - 1) * (sum(j == g[j] for j in B) - 1)
            )
        fixed_edges = sum(
            i == h[i] and j == g[j] for j, s in enumerate(planes) for i in s
        )
        trace = (
            1
            - sum(i == v for i, v in enumerate(h))
            - sum(j == v for j, v in enumerate(g))
            + fixed_edges
        )
        action.append(
            {
                "character": a,
                "local_traces": local,
                "reached_H1": sum(local),
                "all_H1": trace,
            }
        )
    b = blocks[0]
    cycle = []
    for i, j in [(0, 0), (1, 0), (1, 1), (0, 1)]:
        u, l = b["assoc"][i], b["full"][j]
        k, v = edges[u, l]
        cycle.append([X[u], X[v], k, l])
    return {
        "fixed_planes_by_reached_points": hist(map(len, clips)),
        "blocks": blocks,
        "square_paths": cycle,
        "action": action,
        "right_unit_component_sizes": [64] * 7,
    }


def interval(n):
    v = [i for i in range(2, n) if n % i == 0]
    faces = [[()]]
    while faces[-1]:
        faces.append(
            [
                (*f, i)
                for f in faces[-1]
                for i in v
                if not f or (i > f[-1] and i % f[-1] == 0)
            ]
        )
    sizes = [len(f) for f in faces]
    bd = [np.zeros((0, 1), dtype=int)]
    for level in range(1, len(faces)):
        M = np.zeros((sizes[level - 1], sizes[level]), dtype=int)
        for k, f in enumerate(faces[level]):
            for j in range(len(f)):
                M[faces[level - 1].index(f[:j] + f[j + 1 :]), k] = (-1) ** j
        assert not np.any(bd[-1] @ M)
        bd.append(M)
    ranks = [Matrix(C).rank() for C in bd]
    return {
        "flags": sizes[1:-1],
        "reduced_betti_start_at_minus_one": [
            sizes[i] - ranks[i] - ranks[i + 1] for i in range(len(ranks) - 1)
        ],
        "ordinary_euler": sum((-1) ** i * k for i, k in enumerate(sizes[1:])),
    }


def controls():
    x, y = symbols("x y")
    P, Q = x * x + y * y, 2 * x * y
    A, B = x**6 + y**6, x**4 + x * x * y * y + y**4
    assert expand(A * B - P * (x**8 + x**4 * y**4 + y**8)) == 0

    def obs(H):
        return [int(F.subs({x: 1, y: 1})) for F in (H, H.diff(x), H.diff(y))]

    data = []
    for H in (P, Q):
        data.append(
            {
                "first": obs(H),
                "mixed": int(H.diff(x, y)),
                "substitute": obs(H.subs(x, x + y)),
                "multiply": obs(H * (x + y)),
            }
        )
    assert data[0]["multiply"] == data[1]["multiply"]
    signs = {}
    for perm in it.permutations([2, 3, 5]):
        a, b, _c = perm
        signs[f"{a}:{a * b}"] = (-1) ** sum(i > j for i, j in it.combinations(perm, 2))
    for k in [2, 3, 5, 6, 10, 15]:
        assert (
            sum(v for chain, v in signs.items() if k in map(int, chain.split(":"))) == 0
        )
    return {
        "polynomials": data,
        "oriented_circle": signs,
        "intervals": {str(n): interval(n) for n in (3, 4, 6, 12, 18, 30)},
    }


def run():
    return {"fixed": laws(), "historic": controls()}


if __name__ == "__main__":
    emit(run)
