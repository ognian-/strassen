"""Sharp transients with three feasible spare records and a priced terminal seam."""

from fractions import Fraction
from itertools import accumulate, product

from ..fiftyfour._renewal import prefix, step, surcharge
from ..fiftyfour._seams import instances
from ..fiftyfour.sparekeys import prices, solve
from ..fiftythree._wrap import subsets


def envelope(b, u, Q):
    # Floor of the real envelope in units 1/Q. No huge powers for large budgets.
    if not b:
        return 0
    m = min(b - 1, Q.bit_length())
    D = 6 << (2 * m)
    s = Q - (2 * Q + D - 1) // D
    r = Q - (Q + D - 1) // D
    return max(3 * u, 2 * u + s, u + r, 0)


def last(b, Q):
    return 1 + b * Q + envelope(b, 0, Q) if b else 1


def update(x, p, a, Q):
    return max(min(x, p + j * Q) - j * a for j in range(4))


def thin(history, Q):
    """Retain the two nontrivial budgets bracketing the price sum."""
    S = 0
    z = {}
    yield S, z
    for a in history:

        def old(b, z=z, S=S):
            return z.get(b, max(0, 3 * (b * Q - S)))

        S += a
        z = {j: update(old(j), old(j - 1), a, Q) for j in (S // Q, S // Q + 1) if j}
        yield S, z


def check(word, Q, n, cap):
    X = (0,) + (11 * Q,) * n
    for i, ((h, S, K), (T, Z)) in enumerate(
        zip(prefix(word, n, Q), thin(word, Q), strict=True)
    ):
        if i:
            X = step(X, word[i - 1], Q, cap)
        assert S == T
        for b, v in enumerate(X):
            if cap < 3:
                assert v == surcharge(h, S, K, Q, b, cap)
            else:
                u = b * Q - S
                d = 11 * Q * min(b, h) + 3 * b * Q - v
                assert d == Z.get(b, max(0, 3 * u)) and max(0, 3 * u) <= d <= envelope(
                    b, u, Q
                )
    return X


def sharp(Q, n):
    X = (0,) + (11 * Q,) * n
    first = [1] + [None] * n
    for h in range(1, last(n, Q) + 1):
        for b, v in enumerate(X):
            d = 11 * Q * min(b, h) + 3 * b * Q - v
            assert d == envelope(b, b * Q - h + 1, Q), (h, b, d, Q)
            if v == 14 * b * Q and first[b] is None:
                first[b] = h
        X = step(X, 1, Q, 3)
    assert first == [last(b, Q) for b in range(n + 1)]
    return first


def physical(A):
    G = A.G
    A.sp = [subsets(A.P - W, 3) for W in A.K]
    A.G = {}
    states = []
    for j in range(2):
        T = A.T[1 - j]
        states.append(
            [
                (S, tuple((y, T[y]) for y in U))
                for S in A.sp[j]
                for U in subsets(S, 3)
                if all(T[y][1] in A.K[j] or T[y][1] in U for y in U)
            ]
        )
    for i, j in product(range(2), repeat=2):
        rows = {}
        for u in states[i]:
            row = [A.advance(i, j, u, s) for s in A.sp[j]]
            if u in G[i, j]:
                assert row[: len(G[i, j][u])] == G[i, j][u]
            assert all(v in states[j] for v, d, m in row)
            if i == j:
                assert all(not m for v, d, m in row)
            else:
                base = rows[states[i][0]] if rows else row
                for (v, d, m), (w, e, f) in zip(row, base, strict=True):
                    assert (
                        v == w and d == e - len(u[0]) and m == f + len(u[0]) - len(u[1])
                    )
            rows[u] = row
        A.G[i, j] = rows
    counts = A.check()
    full = [v for v in states[0] if len(v[1]) == 3]
    assert bool(full) == (len(A.options) == 3)
    for v in full:
        assert A.advance(0, 0, v, v[0], (A.root,)) == ((v[0], ()), 0, 11)
    return [len(a) for a in states], sum(v for k, v in counts)


def actual(A, shape, period, Q, b, H):
    X = (0,) * (b + 1)
    c = len(A.options)

    rows = []
    clean = 0
    for h, a in enumerate((period * H)[::-1]):
        P = prices(shape, period[-(h + 2) % len(period)], Q)
        q = prices(shape, a, Q)[0] if h else None
        bill, L = A.choices(shape, P, Q, Q, q, "all")
        expected = step(X, a, Q, c) if h else (0,) + (11 * Q,) * b
        X = solve(L, X)
        assert X == expected
        clean += bill

        if not (h + 1) % len(period):
            rows.append([clean, *X])
    return rows


WORDS = ((3, 1, 3, 5), (1, 3, 5, 3))


def sweep(w):
    # Up through three periods the variable appears at most twice. All slopes
    # are integers in [-6,0], and intercepts are multiples of one sixth.
    knots = sorted({Fraction(p, 6 * q) for q in range(1, 7) for p in range(6 * q + 1)})
    rows = []
    for a in knots:
        Q = 6 * a.denominator
        word = tuple(i * Q // 6 for i in w) + (int(a * Q),)
        gaps = []
        for H in range(1, 4):
            X = check((word * H)[:-1][::-1], Q, 4, 3)
            gaps.append(Fraction(56 * Q - X[-1], Q))
        assert gaps[0] > 0 and gaps[2] == 0
        rows.append((a, gaps[1]))
    bends = []
    for i, (a, x) in enumerate(rows):
        if i and i + 1 < len(rows):
            b, y = rows[i - 1]
            d, z = rows[i + 1]
            if (x - y) * (d - a) == (z - x) * (a - b):
                continue
        bends.append([str(a), str(x)])
    return bends


def run(times, inputs):
    # Old one- and two-record controls, including both calendar orientations.
    n = 0
    for Q in range(1, 10):
        for k in (1, 2, 3):
            for W in product(range(Q + 1), repeat=k):
                for c in range(4):
                    check((W * 2)[:-1][::-1], Q, 7, c)
                    n += 1
    grids = [
        [u, sharp(u, 7)]
        for u in [*range(1, 33), 63, 64, 127, 128, 255, 256, 1023, 1024]
    ]
    old = None
    data = []
    for w in WORDS:
        t = w + (4,)
        rev = t[-2::-1] + t[-1:]
        sig = [
            sorted(t),
            [v % 2 for v in accumulate(rev)],
            sorted(v % 6 for v in accumulate(rev)),
        ]
        if old is not None:
            assert sig == old
        old = sig
        data.append([w, sweep(w)])
    boards = []
    for start, shapes, A, _ in instances(times, inputs):
        counts = physical(A)
        rows = []
        for shape in shapes:
            trial = []
            for w in WORDS:
                trace = [
                    actual(A, shape, tuple(i * 6 for i in w) + (k,), 36, 4, 3)
                    for k in [23, 24, 25, 29, 30, 31]
                ]
                trial.append(trace)
            one = actual(A, shape, (1,), 7, 2, last(2, 7))
            if len(A.options) == 3:
                assert [t[1][1][-1] for t in trial] == [56 * 36, 56 * 36 - 6]
                assert one[-2][-1] == 28 * 7 - 1 and one[-1][-1] == 28 * 7
            rows.append([shape, trial, [one[-2], one[-1]]])
        boards.append([start, sorted(A.options), counts, rows])
    return {
        "grid_words": n,
        "sharp": grids,
        "signature": old,
        "bends": data,
        "boards": boards,
    }
