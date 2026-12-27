"""When and at what level can two disconnected pairs be serialized at width four?"""

from collections import Counter
from itertools import combinations, permutations, product
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._batchcuts import patterns, stubs
from ..fiftyfour.tripleslots import audit, build, stock
from ..fiftythree._loads import MASK, physical, table
from ..fiftythree.barriers import loads
from ..fiftytwo._torus import graph
from ..fiftytwo.path import union


def rows(exe, a):
    # The uncharged, nondominated triples. Two marked/local physical positions only.
    data = " ".join(map(str, [2, len(a), *MASK, *a])) + "\n"
    out = {}
    for line in check_output([str(exe)], input=data, text=True).splitlines():
        p, t, u, *bits = map(int, line.split())
        out[p, (t, u)] = [bits[i : i + 3] for i in range(0, len(bits), 3)]
    return out


def portfolios(exe, A):
    sizes = table(A[0])[0]
    assert sizes == table(A[4])[0]
    Z = [rows(exe, A[i]) for i in [0, 4]]
    stats = set()
    counts = Counter()
    for k in (1, 2):
        for q, E in stubs(k):
            sets = [sum(1 << c for c, V in E if i in V) for i in range(len(q))]
            M = list(patterns(q, E, 2))
            for f in product(*[[t for t in range(8) if not t & p] for p in sets]):
                a = sum(sizes[i] for i in f)
                b = sum(sizes[i | j] for i, j in zip(f, sets, strict=True))
                U = set()
                for P in M:
                    for choice in product(
                        *(Z[s][p, r] for s, p, r in zip(q, f, P, strict=True))
                    ):
                        U.add(tuple(map(sum, zip(*choice, strict=True))))
                J = min(max(4 + u, 1 + v, 4 + w) for u, v, w in U)
                counts[k] += 1
                for u, v, w in U:
                    stats.add((a - J, b - J, u - J, v - J, w - J))
    return stats, [counts[1], counts[2]]


def pareto(W):
    """Larger exterior minima and smaller intermediate bills give the harder case."""
    V = []
    for a, b, u, v, w in sorted(W, key=lambda z: (z[2] + z[3] + z[4] - z[0] - z[1], z)):
        if not any(
            x >= a and y >= b and z <= u and t <= v and g <= w for x, y, z, t, g in V
        ):
            V.append((a, b, u, v, w))
    return V


def gaps(V):
    counts = Counter()
    for (a, b, u, v, w), (c, d, x, y, z) in product(V, repeat=2):
        j = min(max(c, b), max(a, d))
        # AABB, ABAB and ABBA. Reversing the arguments supplies the other three.
        for r, s in [(w + x, w + y), (v + y, w + y), (v + y, v + z)]:
            k = max(4 + u + x, 3 + v + x, 2 + r, 1 + s, 4 + w + z)
            counts[j - k] += 1
    return sorted(counts.items())


def overlap(A):
    B = list(A) + list(MASK)
    twice = sum(1 << j for j in range(12) if sum((x >> j) & 1 for x in B) == 2)
    return max(
        (x & y).bit_count() + (x & y & twice).bit_count() for x, y in combinations(B, 2)
    )


def fixed(A, E):
    """Two disconnected local/mixed pairs in a full physical cube order."""
    W = [(MASK[c] << (12 * a)) | (MASK[c] << (12 * b)) for a, b, c in E]
    U = W + [m << (12 * i) for i, B in enumerate(A) for m in B]
    P = (
        [W[1], 768 << 48, 1 << 48]
        + [m << 72 for m in A[6] if not m & ~819]
        + [m << 24 for m in A[2] if not m & ~1591]
    )
    L = [1 << 48, W[8], 3123 << 72, W[9]]
    extra = [A[i][t] << (12 * i) for t in range(10) for i in [1, 5, 7]]
    P.extend(extra[: 18 + (-len(P) - 18) % 4])
    tail = list((Counter(U) - Counter(P + L)).elements())
    return P, L, tail


def greedy(S, F, rng):
    # Only for producing a positive list, with the whole four-call window fixed.
    y = union(F)
    Q = []
    b = 0
    while S:
        one = y
        two = 0
        for m in S:
            two |= one & m
            one |= m
        v = []
        for i, m in enumerate(S):
            t = (b | m) & ((one & ~m) | two)
            v.append((t.bit_count() * 2 + rng.random() * 3, i))
        _, i = min(v)
        m = S.pop(i)
        Q.append(m)
        b |= m
    return Q


def witness(j, A, E, T):
    P, L, suffix = fixed(A, E)
    r = Random(32)
    for _ in range([109, 2, 2][j]):
        B = greedy(P[:], L + suffix, r)
        C = greedy(suffix[:], P + L, r)[::-1]
    assert len(B) == 52
    heights = []
    for order in permutations(range(4)):
        word = B + [L[t] for t in order] + C
        local = list(loads(word))[52:57]
        bill = audit(T, 8, [], E, word, 4)
        together = (
            abs(order.index(0) - order.index(3))
            == abs(order.index(1) - order.index(2))
            == 1
        )
        heights.append([order, local, bill[2], int(together)])
    h = 32 if j == 0 else 31
    assert heights[0][1:3] == [[h, h, h + 2, h - 2, h], h + 4]
    assert min(row[2] for row in heights if row[3]) == h + 5
    full = B + L + C
    U = sorted(full)
    ptr = {m: iter([j for j, t in enumerate(U) if t == m]) for m in set(U)}
    return {
        "minimum": min(t[2] for t in heights if t[3]),
        "permutation": [next(ptr[t]) for t in full],
        "window": heights,
    }


def run(times, inputs):
    S, E = graph(1)
    out = []
    basis = None
    with TemporaryDirectory() as d:
        exe = build(d)
        for j in range(3):
            A = physical(S, E, j)
            W, counts = portfolios(exe, A)
            V = pareto(W)
            if basis is None:
                basis = V
            assert V == basis
            out.append(
                {
                    "overlap": [overlap(A[t]) for t in (0, 4)],
                    "counts": counts,
                    "normalized": len(W),
                    "witness": witness(j, A, E, stock(S, E, j)),
                }
            )
    log = gaps(basis)
    assert log[-1][0] == 0
    return {"hardest": basis, "gaps": log, "policies": out}
