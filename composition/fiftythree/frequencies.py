"""Predict order width by four exact character increments. Test the lifted graphs."""

from functools import cache
from itertools import product
from math import gcd

from ..fiftytwo._torus import graph
from ..fiftytwo.robust import width
from ._loads import indices, packed, union
from .barriers import loads
from .lineage import build, check


def source(n):
    S, E = graph(n)
    m = len(S) // 2
    P = [[(E[12 * k + 3 * i + 2][1] - m) // 4 for i in range(4)] for k in range(n * n)]
    assert all(sorted(q) == list(range(n * n)) for q in zip(*P, strict=True))
    return S, E, P


def predict(n):
    # Sort by cyclic phase, refine ties lexicographically in x,y.
    # Integral statistics throughout (energy of the ramp at each seam).
    S, E, P = source(n)
    stats = []
    N = n * n
    for a, b in product(range(n), repeat=2):
        if gcd(a, b, n) != 1:
            continue

        def phi(k, a=a, b=b):
            return (a * (k // n) + b * (k % n)) % n

        H = sorted(range(N), key=phi)
        steps = [
            [(2 * a * (k % n) + a * i) % n for i in range(2)]
            + [(2 * b * (k // n) + b * i) % n for i in range(2)]
            for k in range(N)
        ]
        assert all(
            (phi(v) - phi(k)) % n == steps[k][i]
            for k, r in enumerate(P)
            for i, v in enumerate(r)
        )
        # Count on the point permutations only, including the inverse arcs.
        reverse = [[None] * 4 for _ in P]
        for k, r in enumerate(P):
            for i, v in enumerate(r):
                reverse[v][i] = k
        for h in range(1, n):
            U = [int(phi(k) < h) for k in range(N)]
            for j in range(4):
                assert sum((U[k] - U[P[k][j]]) ** 2 for k in range(N)) == sum(
                    U[k] != int((phi(k) + steps[k][j]) % n < h) for k in range(N)
                )
        curves = [0]
        wave = [0] * 4
        seen = set()
        for k in H:
            for i in range(4):
                for v in (P[k][i], reverse[k][i]):
                    if k != v:
                        wave[i] += -1 if v in seen else 1
            seen.add(k)
            curves.append(sum(wave))
        assert not any(wave)
        stats.append([max(curves), sum(curves), a, b, H, curves])
    win = min(stats)
    control = next(s for s in stats if s[4] == list(range(N)))
    result = []
    for f in (win, control):
        H = f[4]
        edges = [e for k in H for e in range(12 * k, 12 * k + 12)]
        curve = [0]
        inc = [0] * len(S)
        for e in edges:
            i, j, _c = E[e]
            h = curve[-1]
            for v in i, j:
                h += (1, 0, -1)[inc[v]]
                inc[v] += 1
            curve.append(h)
        assert f[-1] == curve[::12]
        # At a point boundary the only mixed vertices are the right
        # ports whose external edge has the opposite status to the cycle.
        result.append(
            [*f[:4], max(curve), max(h - f[-1][i // 12] for i, h in enumerate(curve))]
        )
    return [n, len(stats), *result]


def price(G):
    """Minimum over mixed-edge orders of the forced mark lower bound.
    Compare physical schedules, issuing already available products first."""
    k = len(G)
    T, M, V = build(G)
    check((8 * k, 2, 3), T)
    marks = tuple(packed(M[e], 2 * k) for e in range(k))
    Z = tuple(packed(z, 2 * k) for _, _, z in T)
    assert all(sum(z >> i & 1 for z in Z) >= 2 for i in indices(union(marks)))
    bits = sorted(
        {sum(1 << (i // 24) for i in {(j // 24) * 24 for j in indices(z)}) for z in Z}
    )

    def scope(z):
        return sum(1 << j for j in {i // 24 for i in indices(z)})

    group = {g: [] for g in bits}
    for z in Z:
        group[scope(z)].append(z)
    full = (1 << k) - 1

    @cache
    def sums(s):
        return union(marks[i] for i in indices(s))

    @cache
    def paid(s):
        return union(union(t) for g, t in group.items() if not g & ~s)

    @cache
    def later(s):
        return union(union(t) for g, t in group.items() if g & ~s)

    def step(s, e, issue):
        t = s | (1 << e)
        b = sums(s) & sums(full ^ s)
        a = sums(t) & sums(full ^ t)
        # Each mark bit occurs elsewhere, so must be live before or after.
        h = max(
            b.bit_count(),
            a.bit_count(),
            (b.bit_count() + a.bit_count() + (marks[e] & ~(a | b)).bit_count() + 1)
            // 2,
        )
        if not issue:
            return h
        L = [z for g, q in group.items() if g & ~s and not g & ~t for z in q]
        pre, post = paid(s), later(t)
        R = [post]
        for m in L[::-1]:
            R.append(R[-1] | m)
        peak = 0
        for x, m in enumerate(L):
            peak = max(peak, (pre & R[-1 - x]).bit_count())
            pre |= m
        return h, peak, L

    D = {0: ((0, ()), (0, ()))}
    for t in range(1, 1 << k):
        opts = [[], []]
        for e in indices(t):
            s = t ^ (1 << e)
            l, r, _ = step(s, e, True)
            for i, y in enumerate([l, r]):
                m, X = D[s][i]
                opts[i].append((max(m, y), X + (e,)))
        D[t] = tuple(min(a) for a in opts)
    lo, hi = D[full]
    seq = []
    s = 0
    for e in hi[1]:
        seq.extend(step(s, e, True)[-1])
        s |= 1 << e
    assert sorted(seq) == sorted(Z) and max(loads(seq)) == hi[0] >= lo[0]
    return [G, lo, hi, marks, V, seq]


def run(times, inputs):
    S, E = graph(1)
    H = [(i, j) for i, j, c in E]
    P = [(i // 2, (i + 1) // 2) for i in range(len(E))]
    return {
        "ramps": [predict(n) for n in (1, 2, 3, 4, 5, 6, 7, 8, 11, 12)],
        "width": width(len(S), E),
        "path": price(P),
        "cycle": price(H),
    }
