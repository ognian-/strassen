"""Unordered binary trees. Fixed gate labels are the original physical ones."""

from functools import cache
from itertools import combinations
from math import prod

from ._programs import base

ROOTS = (66, 55, 59, 61, 65)
CLUSTERS = ((50, 51, 52, 66), (54, 55), (56, 57, 58, 59), (60, 61), (62, 63, 65))
FIXED = (*range(19, 50), 53, 64)
OPEN = (*range(19, 32), 39, 40, 41, 46, 47, 48)


def tree(t, a, G):
    if a not in G:
        return (a,)
    x, y = map(abs, t["ops"][a - 19][1:])
    return tuple(sorted([tree(t, j, G) for j in (x, y)], key=leaves))


def leaves(t):
    if len(t) == 1:
        return t
    return tuple(sorted(leaves(t[0]) + leaves(t[1])))


def trees(t):
    return [tree(t, r, G) for r, G in zip(ROOTS, CLUSTERS, strict=True)]


def merge(f, i, j):
    return tuple(
        sorted(
            [t for a, t in enumerate(f) if a not in (i, j)] + [(f[i], f[j])], key=leaves
        )
    )


@cache
def forests(L):
    start = tuple((a,) for a in L)
    idx = {start: 0}
    queue = [start]
    rows = []
    for f in queue:
        entries = []
        for i, j in combinations(range(len(f)), 2):
            h = merge(f, i, j)
            if h not in idx:
                idx[h] = len(idx)
                queue.append(h)
            entries.append(
                [
                    f[i][0] if len(f[i]) == 1 else 0,
                    f[j][0] if len(f[j]) == 1 else 0,
                    idx[h],
                ]
            )
        free = [t[0] for t in f if len(t) == 1]
        rows.append([free, entries])
    finals = [f[0] for f in queue if len(f) == 1]
    assert all(len(f) == 1 for f in queue[-len(finals) :])
    return rows, finals


@cache
def axes():
    return [forests(leaves(t))[1] for t in trees(base())]


def identify(t):
    return tuple(A.index(x) for A, x in zip(axes(), trees(t), strict=True))


def number(indices):
    result = 0
    for A, i in zip(axes(), indices, strict=True):
        result = result * len(A) + i
    return result


def unrank(n):
    k = []
    for A in reversed(axes()):
        n, i = divmod(n, len(A))
        k.append(i)
    assert n == 0
    return tuple(reversed(k))


def synthesize(indices):
    """Assign the original labels bottom up. Internal plus signs are positive."""
    t = base()
    data = t["ops"][:]

    def make(x, G, T):
        sign = {
            abs(k): 1 if k > 0 else -1
            for i in G
            for k in data[i - 19][1:]
            if abs(k) not in G
        }
        assert all(k > 0 for i in G for k in data[i - 19][1:] if abs(k) in G)
        ids = iter(G)

        def walk(u):
            if len(u) == 1:
                return sign[u[0]] * u[0]
            a, b = map(walk, u)
            j = next(ids)
            data[j - 19] = ["+", a, b]
            return j

        assert walk(x) == T

    for A, i, G, r in zip(axes(), indices, CLUSTERS, ROOTS, strict=True):
        make(A[i], G, r)
    q = dict(t, ops=data)
    assert identify(q) == indices
    return q


def feed():
    t = base()
    assert sorted((*FIXED, *sum(CLUSTERS, ()))) == list(range(19, 67))
    assert set(map(abs, t["outputs"])) == {53, *ROOTS}
    data = []
    for i in FIXED:
        a, b = map(abs, t["ops"][i - 19][1:])
        assert all(k < 19 or k in FIXED for k in (a, b))
        data.extend((i, a, b))
    for f in trees(t):
        R, A = forests(leaves(f))
        data.extend((len(R), len(A)))
        for single, entries in R:
            data.extend([len(single), *single, len(entries)])
            for row in entries:
                data.extend(row)
    data.append(prod(map(len, axes())))
    return " ".join(map(str, data)) + "\n"


def neighbors(x):
    """Swap a subtree with either of its sibling's children."""
    if len(x) == 1:
        return

    def branch(a, b):
        return tuple(sorted((a, b), key=leaves))

    for a, b in (x, x[::-1]):
        if len(a) == 1:
            continue
        for u, v in (a, a[::-1]):
            yield branch(branch(u, b), v)
        for z in neighbors(a):
            yield branch(z, b)


@cache
def distances():
    out = []
    for A, x in zip(axes(), trees(base()), strict=True):
        queue = [x]
        path = {x: ()}
        for p in queue:
            for q in neighbors(p):
                if q not in path:
                    path[q] = path[p] + (q,)
                    queue.append(q)
        assert set(A) == set(path)
        out.append([path[q] for q in A])
    return out


def edit(indices):
    from ._programs import alternatives

    t = base()
    moves = []
    for j, k in enumerate(indices):
        for x in distances()[j][k]:
            b, t = next(
                (e, h)
                for e, h in alternatives(t)
                if e and e[1] in CLUSTERS[j] and tree(h, ROOTS[j], CLUSTERS[j]) == x
            )
            moves.append(b)
    assert identify(t) == indices
    return moves, t


def index(K, D):
    """Minimum packed edge payload among all complete fixed orders."""
    from itertools import permutations
    from math import prod

    import numpy as np

    shape = tuple(map(len, axes()))
    V = np.zeros((prod(shape), 19), dtype=np.uint8)
    V[K] = D
    codes, rows = np.unique(D, axis=0, return_inverse=True)
    labels = np.vstack((np.zeros((1, 19), np.uint8), codes))
    H = np.zeros(prod(shape), dtype=np.int32)
    H[K] = rows + 1
    data = H.reshape(shape).astype(np.int32)
    assert np.all(labels[0] == 0) and np.all(labels[1:] != 0)
    counts = []
    for mask in range(32):
        J = sorted(range(5), key=lambda j: not (mask >> j & 1))
        cols = prod(shape[i] for i in J if not mask >> i & 1)
        W = data.transpose(J).reshape(-1, cols)
        counts.append(len({v.tobytes() for v in W}) if cols > 1 else len(labels))

    def sizes(p):
        fixed = 0
        edges = bits = 0
        for j in p:
            n = counts[fixed] * shape[j]
            fixed |= 1 << j
            edges += n
            bits += n * (counts[fixed] - 1).bit_length()
        return bits, edges, p

    orders = sorted(sizes(p) for p in permutations(range(5)))
    _, _, best = orders[0]
    W = data.transpose(best)
    tables = []
    for i in reversed(best):
        records = {}
        rows = []
        for r in W.reshape(-1, shape[i]):
            key = r.tobytes()
            if key not in records:
                records[key] = len(records)
            rows.append(records[key])
        tables.append([np.frombuffer(k, np.int32).tolist() for k in records])
        W = np.array(rows, np.int32).reshape(W.shape[:-1])
    out = {
        "answers": labels.tolist(),
        "widths": counts,
        "orders": orders,
        "layers": tables[::-1],
    }
    assert np.array_equal(expand(out), V)
    return out


def expand(table):
    import numpy as np

    p = table["orders"][0][2]
    node = np.array(0, dtype=np.int32)
    for L in table["layers"]:
        node = np.array(L, dtype=np.int32)[node]
    V = node.transpose(np.argsort(p)).ravel()
    return np.array(table["answers"], dtype=np.uint8)[V]
