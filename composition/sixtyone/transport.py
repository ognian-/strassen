"""Sign lifts of oriented chamber changes and the price of permitting square fillings."""

import itertools as it
from collections import Counter

import numpy as np

from ._write import emit
from .lifts import HALVES, OMEGA, E, I, J, Order, exact_divide

edges = [(x, x ^ (1 << i)) for x in range(16) for i in range(4) if not x >> i & 1]
pairs = list(it.combinations(range(4), 2))


def label(x, y):
    i = (x ^ y).bit_length() - 1
    return sum(1 << j for j, (a, b) in enumerate(pairs) if i == b and x >> a & 1)


def cycles():
    G = [[] for _ in range(16)]
    for j, (x, y) in enumerate(edges):
        g = label(x, y)
        G[x].append((y, g, 1 << j))
        G[y].append((x, g, 1 << j))
    counts = Counter()
    neutral = {}

    def dfs(x, trail, vis, m, c):
        for y, g, e in G[x]:
            if y == trail[0] and trail[1] < x and len(trail) >= 4:
                counts[len(trail)] += 1
                assert g != m
                if blind(m ^ g):
                    neutral[c | e] = trail
            elif y > trail[0] and not vis >> y & 1:
                dfs(y, [*trail, y], vis | 1 << y, m ^ g, c | e)

    for x in range(16):
        dfs(x, [x], 1 << x, 0, 0)
    return counts, neutral


def lift(i, r):
    U = I
    for j in range(3):
        if r >> j & 1:
            U = U @ E[j + 1]
    U = U @ E[4 + i]
    D = I.copy()
    for j in range(3):
        if r >> j & 1:
            D[j + 1, j + 1] = -1
    D[i + 4, i + 4] = -1
    X = I.copy()
    X[1:, 1:] *= -1
    return U, D, X @ U @ X


def verify_lifts():
    orders = [Order(name) for name in ("graves", "double", "octaves")]
    signs = [1, 2, 4, 7]
    T = {}
    for i, r in it.product(range(4), signs):
        U, D, V = T[i, r] = lift(i, r)
        for o in orders:
            for M in (U, D, V):
                exact_divide(o.V @ M @ o.U, 2)
                assert np.array_equal(M @ M.T, I)
        for j in range(8):
            assert np.array_equal(U @ E[j] @ U.T, D[j, j] * E[j])
            p = U[:, j]
            assert np.array_equal(np.einsum("i,ijk->jk", p, E) @ V, D @ E[j])
    out = {}
    for law in it.product(signs, repeat=4):
        mask = 0
        for k, (i, j) in enumerate(pairs):
            bit = (law[i] & law[j]).bit_count() % 2
            mask += bit << k
            for b, M, N in zip([bit, 0, bit], T[i, law[i]], T[j, law[j]], strict=True):
                assert np.array_equal(M @ N @ M.T @ N.T, (-1) ** b * I)
        out.setdefault(mask, []).append(law)
    return out


def corrections(laws):
    # A vertex change toggles the signs at every incident edge.
    basis = [sum(1 << j for j, e in enumerate(edges) if i in e) for i in range(1, 16)]
    code = [0]
    for b in basis:
        code.extend([q ^ b for q in code])
    classes = {}
    for mask, assignments in sorted(laws.items()):
        g = sum(((label(*e) & mask).bit_count() % 2) << j for j, e in enumerate(edges))
        choices = [g ^ v for v in code]
        m = min(t.bit_count() for t in choices)
        opt = [t for t in choices if t.bit_count() == m]
        w = min(opt)
        classes[mask] = {
            "minimum": m,
            "count": len(opt),
            "laws": len(assignments),
            "eg": assignments[0],
            "sample": [edges[i] for i in range(32) if w >> i & 1],
        }
    return classes


def braid():
    # Denominators are sqrt(2) for the adjacent positive crossings.
    ids = [1, 4, 5, 6, 7]
    W = [I + E[a] @ E[b] for a, b in it.pairwise(ids)]
    assert all(np.array_equal(w @ w.T, 2 * I) for w in W)
    for i, j in pairs:
        u, v = W[i], W[j]
        assert (
            np.array_equal(u @ v @ u, v @ u @ v)
            if j == i + 1
            else np.array_equal(u @ v, v @ u)
        )
    X, Y = [exact_divide(w @ w, 2) for w in W[:2]]
    assert np.array_equal(X @ Y @ X.T @ Y.T, -I)
    assert np.array_equal(np.linalg.matrix_power(W[0] @ W[1], 3), -8 * I)
    Z = np.linalg.matrix_power(W[0] @ W[1] @ W[2] @ W[3], 5)
    assert np.array_equal(Z, I * 1024) or np.array_equal(Z, -I * 1024)
    A = X
    for j in range(4):
        if j:
            A = exact_divide(W[j] @ A @ W[j].T, 2)
        assert np.array_equal(A, lift(j, 1)[0])
    H = J @ OMEGA
    for k, s in enumerate([1, -1]):
        assert np.array_equal(exact_divide(s * J + H, 2), s * HALVES[k])
    return {"commutator": -1, "central3": -1, "central5": int(Z[0, 0]) // 1024}


def blind(m):
    return not (
        m.bit_count() % 2
        or any(
            sum((m >> j) & 1 for j, t in enumerate(pairs) if i in t) % 2
            for i in range(4)
        )
    )


def five():
    word = [0, 1, 0, 2, 0, 3, 1, 2, 4, 1, 2, 3, 1, 4, 0, 3, 4, 3, 2, 4]
    loc = 0
    tour = []
    matrix = [[0] * 5 for _ in range(5)]
    for i in word:
        tour.append(loc)
        for j in range(5):
            if j != i:
                matrix[j][i] += (loc >> j) & 1
        loc ^= 1 << i
    assert len(set(tour)) == 20 and not loc
    assert all(v % 2 == 0 for r in matrix for v in r)
    return {"word": word, "tour": tour, "parities": matrix}


def flat(T):
    labels = {}
    paths = [[] for _ in range(16)]
    while T:
        i = T & -T
        T ^= i
        a, b = edges[i.bit_length() - 1]
        l = label(a, b)
        paths[a].append((b, l))
        paths[b].append((a, l))
    for root in range(16):
        if root in labels:
            continue
        labels[root] = 0
        stack = [root]
        while stack:
            x = stack.pop()
            for y, l in paths[x]:
                z = labels[x] ^ l
                if y not in labels:
                    labels[y] = z
                    stack.append(y)
                elif not blind(labels[y] ^ z):
                    return False
    return True


def group():
    index = {x: i for i, x in enumerate(edges)}
    for t in it.permutations(range(4)):
        v = [sum((x >> j & 1) << t[j] for j in range(4)) for x in range(16)]
        for w in range(16):
            yield [1 << index[tuple(sorted([v[x] ^ w, v[y] ^ w]))] for x, y in edges]


def rank(m):
    parent = list(range(16))

    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x

    r = m.bit_count()
    for i, (x, y) in enumerate(edges):
        if m >> i & 1 and root(x) != root(y):
            parent[root(x)] = root(y)
            r -= 1
    return r


def restricted(b):
    actions = list(group())
    reps = {0}
    out = []
    while reps:
        out.append([[s, rank(s)] for s in sorted(reps)])
        more = set()
        skipped = set()
        for u in reps:
            for v in b:
                z = u | v
                if z != u and z not in skipped and flat(z):
                    where = [i for i in range(32) if z >> i & 1]
                    orbit = {sum(g[i] for i in where) for g in actions}
                    skipped.update(orbit)
                    more.add(min(orbit))
        reps = more
    return out


def edge5(x, y):
    i = (x ^ y).bit_length() - 1
    v = 0
    for j in range(i):
        if x >> j & 1:
            v ^= 32 | (1 << i) | (1 << j)
    return v


def potential(s):
    H = [[] for i in range(16)]
    for j, (x, y) in enumerate(edges):
        if s >> j & 1:
            H[x].append(y)
            H[y].append(x)
    Z = [-1] * 16
    blocks = []
    for i in range(16):
        if Z[i] >= 0:
            continue
        block = []
        queue = [i]
        Z[i] = 0
        while queue:
            x = queue.pop()
            block.append(x)
            for y in H[x]:
                a = Z[x] ^ edge5(x, y)
                if Z[y] == -1:
                    Z[y] = a
                    queue.append(y)
                else:
                    assert Z[y] == a
        blocks.append(block)
    return Z, blocks


def act(x, g):
    return sum(g[i] for i in range(32) if x >> i & 1)


def extend(u, m):
    S = {u}
    while next(iter(S)).bit_count() < m:
        S = {
            t | 1 << j
            for t in S
            for j in range(32)
            if not t >> j & 1 and rank(t | 1 << j) == 2
        }
    return S


def menus(reps):
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    acts = list(group())
    lower = set()
    upper = set()
    for s, k in reps:
        assert k == 2
        stab = [g for g in acts if act(s, g) == s]
        for m in (15, 16, 17):
            chosen = {min(act(z, g) for g in stab) for z in extend(s, m)}
            if m == 17:
                lower.update(chosen)
            upper.update(act(z, g) for g in acts for z in chosen)
    lower = sorted(lower)
    upper = sorted(upper)
    S = f"{len(lower)} {len(upper)}\n" + " ".join(map(str, lower + upper)) + "\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "join"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(path),
            ],
            check=True,
        )
        ans = subprocess.check_output([path], text=True, input=S).splitlines()
    out = []
    for row in ans:
        E, c, u, v, *counts = map(int, row.split())
        a, _ = potential(u)
        b, parts = potential(v)
        cross = []
        for U in parts:
            by = {}
            for i in U:
                by.setdefault(a[i] ^ b[i] ^ edge5(i, i + 16), []).append(i)
            cross += max(by.values(), key=len)
        assert len(cross) == c and E == v.bit_count()
        out.append(
            {
                "first": u,
                "second": v,
                "vertical": cross,
                "retained": 17 + E + c,
                "E": E,
                "histogram": counts,
            }
        )
    # A connected upper face using eight verticals has one full parity
    # class of anchored labels. The other class is an independent set.
    ratings = Counter()
    for mask in lower:
        z, _ = potential(mask)
        p = [v ^ edge5(i, i + 16) for i, v in enumerate(z)]
        for color in range(2):
            number = 0
            for i in range(16):
                if i.bit_count() % 2 == color:
                    scores = Counter(
                        p[i ^ (1 << j)] ^ edge5(i, i ^ (1 << j)) for j in range(4)
                    )
                    number += max(scores.values())
            ratings[number] += 1
    assert max(ratings) == 14
    assert [z["retained"] for z in out[1:]] == [40, 40]
    return {"bottom": len(lower), "top": len(upper), "cases": out, "ratings": ratings}


def run():
    laws = verify_lifts()
    assert all(1 << j in laws for j in range(6))
    c, n = cycles()
    r = restricted(n)
    assert max(y for row in r for _, y in row) == 2
    return {
        "corrections": corrections(laws),
        "braid": braid(),
        "cycles": c,
        "restricted": Counter(map(len, n.values())),
        "unions": r,
        "neutral": five(),
        "join": menus(r[-1]),
    }


if __name__ == "__main__":
    emit(run)
