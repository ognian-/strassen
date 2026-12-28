"""Price flow on an arbitrary number of optional keys, with physical probes."""

from itertools import pairwise, product

from ..fiftyfive.thirdrent import WORDS, actual, envelope, physical
from ..fiftyfour._renewal import step
from ..fiftyfour._seams import Physical, instances
from ..fiftyfour.common import past
from ..fiftythree._wrap import graph, subsets

PROBES = {
    # capacity, denominator, margins in evaluation order, alternatives
    3: (5, (1, 2, 4), [(1, (2, 2, 3), 1), (2, (3, 3, 1), 3)]),
    4: (
        8,
        (1, 1, 2, 4, 4, 5, 6),
        [
            (2, (1, 1, 2, 4, 4, 6, 5), 2),
            (3, (2, 4, 6, 3, 2, 3, 3), 4),
            (4, (1, 3, 4, 4, 2, 3, 6), 6),
        ],
    ),
}


def flow(y, a, Q):
    out = [(x // Q) * a + min(x % Q, a) for x in y]
    return (0, *[x + g - h for x, g, h in zip(y[1:], out, out[1:])])


def deficits(W, Q, c, b):
    X = (0,) + (11 * Q,) * b
    for a in W:
        X = step(X, a, Q, c)
    return tuple((11 * min(i, len(W) + 1) + c * i) * Q - x for i, x in enumerate(X))


def finite(c, Q, n):
    # Every active count, and every split of the next price.
    Z = {(0,) + (c * Q,) * (n + 1)}
    checks = 0
    for k in range(n):
        U = set()
        for y in Z:
            active = [v for v in y if 0 < v < c * Q]
            assert len(active) <= c and all(u + Q <= v for u, v in pairwise(active))
            assert list(y) == sorted(y)
            for a in range(Q + 1):
                z = flow(y, a, Q)
                U.add(z)
                for l in range(1, a):
                    t = flow(flow(y, l, Q), a - l, Q)
                    i = 0
                    for j, k0 in zip(z, t, strict=True):
                        i += k0 - j
                        assert i >= 0
                    checks += 1
        Z = U
    return [c, Q, n, len(Z), checks]


def periods(c, Q, n):
    y = (0,) + (c * Q,) * n
    X = (0,) + (11 * Q,) * n
    done = []
    for h in range(1, 2 + (n + c) * Q):
        s = 0
        for b, v in enumerate(y):
            s += v
            assert X[b] + s == (11 * min(h, b) + c * b) * Q
            if c == 3:
                assert s == envelope(b, b * Q - h + 1, Q)
            if b == len(done) + 1 and s == 0:
                done.append(h)
        if len(done) == n:
            return done
        X = step(X, 1, Q, c)
        y = flow(y, 1, Q)
    raise AssertionError


def star():
    root = ((), 0, 1, 1)
    tags = tuple(
        frozenset({root, *[(root, 1, j, 1) for j in leaves]})
        for leaves in (range(2, 12), (*range(2, 8), *range(12, 16)))
    )
    P = set(range(1, 16))
    G, n = graph(*tags, P)
    A = Physical(tags, P, G)
    A.sp = [subsets(P - S, 4) for S in A.K]
    A.G = {}
    states = []
    for i in range(2):
        T = A.T[1 - i]
        states.append(
            [(s, tuple((y, T[y]) for y in t)) for s in A.sp[i] for t in subsets(s, 4)]
        )
    for i, j in product(range(2), repeat=2):
        rows = {}
        for u in states[i]:
            rows[u] = v = [A.advance(i, j, u, s) for s in A.sp[j]]
            if u in G[i, j]:
                assert v[: len(G[i, j][u])] == G[i, j][u]
            assert all(w in states[j] for w, d, m in v)
            if i != j:
                assert all(
                    d == 4 - len(u[0])
                    and m == len(u[0]) - len(u[1])
                    and w[0] == tuple(y for y, f in w[1])
                    for w, d, m in v
                )
        A.G[i, j] = rows
    counts = A.check()
    return A, [n, len(states[0]), sum(v for k, v in counts)]


def price(A, shape, c):
    Q, W, variants = PROBES[c]
    cap = len(A.options)
    rows = []

    def record(seq):
        Z = actual(A, shape, tuple(reversed(seq)) + (0,), Q, c + 1, 1)[0]
        D = deficits(seq, Q, cap, c + 1)
        assert (
            tuple(
                (11 * min(i, len(seq) + 1) + cap * i) * Q - x
                for i, x in enumerate(Z[1:])
            )
            == D
        )
        return [Z, D]

    base = record(W)
    for i, V, z in variants:
        assert len(W) == len(V) and sum(W) == sum(V)
        before = record(V)
        after = [record(B + (z,)) for B in (W, V)]
        if cap == c:
            assert all(
                y - x == (j == i)
                for j, (x, y) in enumerate(zip(base[1], before[1], strict=True))
            )
            assert after[1][1][i] == after[0][1][i] + 1
        rows.append([i, before, z, after])
    return [base, rows]


def run(times, inputs):
    old = past(55, "thirdrent")
    rows = []
    for (start, shapes, A, _), previous in zip(
        instances(times, inputs), old["boards"], strict=True
    ):
        counts = list(physical(A))
        assert previous[:3] == [start, sorted(A.options), counts]
        for j, shape in enumerate(shapes):
            # Repeat every LV contact, including both sides and terminal damage.
            controls = previous[3][j]
            assert list(shape) == controls[0]
            for w, prior in zip(WORDS, controls[1], strict=True):
                for k, r in zip((23, 24, 25, 29, 30, 31), prior, strict=True):
                    assert (
                        actual(A, shape, tuple(i * 6 for i in w) + (k,), 36, 4, 3) == r
                    )
            terminal = actual(A, shape, (1,), 7, 2, periods(3, 7, 2)[1])
            assert terminal[-2:] == controls[2] and terminal[0][2:] == [77, 77]
            rows.append([start, j, len(A.options), price(A, shape, 3)])
    B, stats = star()
    trials = [[shape, price(B, shape, 4)] for shape in shapes]
    return {
        "merges": [finite(c, q, 5) for c in range(1, 9) for q in range(1, 7)],
        "horizons": [
            [c, q, periods(c, q, 8)]
            for c in range(1, 12)
            for q in [*range(1, 19), 31, 32, 63, 64]
        ],
        "probes": sorted(PROBES.items()),
        "boards": rows,
        "star": [stats, trials],
    }
