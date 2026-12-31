"""Two rotations on the actual alphabetic search trees. Count all minimizers."""

from bisect import bisect_right
from collections import Counter
from itertools import accumulate, pairwise

from ..fiftyeight.calibrations_rotate import charge, decode, weights
from ..fiftyeight.calibrations_stream import SCALE, series
from ..fiftyseven.calibrations_packets import alphabetic, membership
from ..fiftyseven.calibrations_pascal import address, kernel, look, sample
from ..fiftysix.missbranch import code
from ..fortyseven.common import past


def nav(Z):
    L, R = weights(Z)
    n = len(Z)
    for W, lower in ((L, True), (R, False)):
        sums = list(
            accumulate(
                (
                    sum(Z[i][j] for i in range(n) if (j < i if lower else j > i))
                    for j in range(n)
                ),
                initial=0,
            )
        )
        for p, row in enumerate(W):
            W[p] = [32 * x + 2 * y for x, y in zip(row, sums, strict=True)]
    return L, R


def make(T, spec):
    if isinstance(spec, int):
        return T[spec]
    p, L, R = spec
    return (p, make(T, L), make(T, R))


def ordered(L, R):
    # Categories 0,1,2 disjoint,2 adjacent,independent.
    n = len(L)
    V, W = {}, {}
    D = {}
    for i in range(n):
        X = (0, 1, (i,), (i,))
        D[i, i + 1] = [X, None, None, None]
        V[i, i + 1] = W[i, i + 1] = (0, 1, (i,))
    for size in range(2, n + 1):
        for i in range(n - size + 1):
            j = i + size
            best = [None] * 4

            def post(k, z, m, a, b, best=best):
                v = best[k]
                if v is None or z < v[0]:
                    best[k] = (z, m, a, b)
                elif z == v[0]:
                    best[k] = (z, v[1] + m, v[2], v[3])

            for U, P in ((V, L), (W, R)):
                cost = None
                for p in range(i + 1, j):
                    u, c, x = U[i, p]
                    v, d, y = U[p, j]
                    w = P[p][j] - P[p][i] + u + v
                    if cost is None or w < cost:
                        cost, m, T = w, c * d, (p, x, y)
                    elif cost == w:
                        m += c * d
                U[i, j] = (cost, m, T)
            for p in range(i + 1, j):
                k = L[p][j] - L[p][i] + R[p][j] - R[p][i]
                for a, b, nc in (
                    (0, 0, 0),
                    (1, 0, 1),
                    (0, 1, 1),
                    (2, 0, 2),
                    (0, 2, 2),
                    (1, 1, 2),
                    (3, 0, 3),
                    (0, 3, 3),
                ):
                    A = D[i, p][a]
                    B = D[p, j][b]
                    if A and B:
                        post(
                            nc,
                            A[0] + B[0] + k,
                            A[1] * B[1],
                            (p, A[2], B[2]),
                            (p, A[3], B[3]),
                        )
                for q in range(p + 1, j):
                    parts = (D[i, p], D[p, q], D[q, j])
                    choices = ((p, 0, (q, 1, 2)), (q, (p, 0, 1), 2))
                    cuts = [
                        (
                            U[p][j] - U[p][i] + U[q][j] - U[q][p],
                            U[q][j] - U[q][i] + U[p][q] - U[p][i],
                        )
                        for U in (L, R)
                    ]
                    for a, b, d in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
                        X, Y, Z = parts[0][a], parts[1][b], parts[2][d]
                        if X and Y and Z:
                            group = 1 + a + b + d
                            t = X[0] + Y[0] + Z[0]
                            for u, v in ((0, 1), (1, 0)):
                                y = t + cuts[0][u] + cuts[1][v]
                                if best[group] is None or y <= best[group][0]:
                                    post(
                                        group,
                                        y,
                                        X[1] * Y[1] * Z[1],
                                        make((X[2], Y[2], Z[2]), choices[u]),
                                        make((X[3], Y[3], Z[3]), choices[v]),
                                    )
                    for r in range(q + 1, j):
                        A, B, C, E = D[i, p][0], D[p, q][0], D[q, r][0], D[r, j][0]
                        f = A[0] + B[0] + C[0] + E[0]
                        # Five brackets in cyclic order. A diagonal requires
                        # two adjacent rotations and loses two intervals.
                        G = []
                        for U in (L, R):
                            a = U[p][q] - U[p][i]
                            b = U[q][r] - U[q][p]
                            c = U[r][j] - U[r][q]
                            l = U[r][j] - U[r][i]
                            h = U[p][j] - U[p][i]
                            G.append(
                                (
                                    l + U[q][r] - U[q][i] + a,
                                    l + U[p][r] - U[p][i] + b,
                                    h + U[r][j] - U[r][p] + b,
                                    h + U[q][j] - U[q][p] + c,
                                    U[q][j] - U[q][i] + a + c,
                                )
                            )
                        for u in range(5):
                            for v in ((u + 2) % 5, (u + 3) % 5):
                                z = f + G[0][u] + G[1][v]
                                if best[3] is None or z <= best[3][0]:
                                    P = (
                                        (r, (q, (p, 0, 1), 2), 3),
                                        (r, (p, 0, (q, 1, 2)), 3),
                                        (p, 0, (r, (q, 1, 2), 3)),
                                        (p, 0, (q, 1, (r, 2, 3))),
                                        (q, (p, 0, 1), (r, 2, 3)),
                                    )
                                    X = (A[2], B[2], C[2], E[2])
                                    post(
                                        3,
                                        z,
                                        A[1] * B[1] * C[1] * E[1],
                                        make(X, P[u]),
                                        make(X, P[v]),
                                    )
            D[i, j] = best
    x, a, S = V[0, n]
    y, b, T = W[0, n]
    return D[0, n] + [(x + y, a * b, S, T)]


def neighbors(t):
    if len(t) == 1:
        return
    p, x, y = t
    if len(x) > 1:
        q, a, b = x
        yield (p, q), (q, a, (p, b, y))
    if len(y) > 1:
        q, a, b = y
        yield (p, q), (q, (p, x, a), b)
    for u, z in neighbors(x):
        yield u, (p, z, y)
    for u, z in neighbors(y):
        yield u, (p, x, z)


def route(A, B, k):
    if k == 0 or k == 4:
        assert k == 4 or A == B
        return []
    for x, T in neighbors(A):
        if k == 1 and T == B:
            return [x]
        if k >= 2:
            for y, U in neighbors(T):
                if U == B and bool(set(x) & set(y)) == (k == 3):
                    return [x, y]
    raise AssertionError("rotation not found")


def trial(H, j, q, control):
    n = len(H)
    N = sum(H)
    den = 32 * N * N
    L, R = nav(kernel(H, q))
    results = ordered(L, R)
    x, X = sample(59311, j, N, q)
    cum = list(accumulate(H))
    ix = [bisect_right(cum, t) for t in [x] + X]
    tally = Counter(pairwise(ix))
    _, raw, words, s, *_ = control["descriptor"]
    misses = sum(c for (i, r), c in tally.items() if i != r)
    descriptors = min(misses * raw, 8 * s + misses * words)
    d = (n - 1).bit_length()
    core = 32 * (descriptors + 1 + d + 2 * n - 1) + d
    core += sum(
        c * (32 * ((i > 0) + (r >= i and i + 1 < n)) + (i ^ r).bit_count())
        for (i, r), c in tally.items()
    )
    data = []
    for k, (v, m, A, B) in enumerate(results):
        assert v == charge(L, A, 0, n) + charge(R, B, 0, n)
        ops = route(A, B, k)
        bits = (
            2 * n - 1
            if k == 4
            else 0
            if k == 0
            else 2 + len(ops) * (n - 3).bit_length()
        )
        suffix = visits = 0
        for (i, r), c in tally.items():
            if i == r:
                continue
            t = A if r < i else B
            suffix += c * look(i, r, t)
            visits += c * look(i, r, t, True)
        data.append(
            [
                v,
                m,
                code(A),
                code(B),
                ops,
                bits,
                v * len(X) + 32 * bits * den,
                suffix,
                visits,
                core + 32 * (suffix + bits) + 2 * visits,
            ]
        )
    C = decode(control["codes"][0])
    old = charge(L, C, 0, n) + charge(R, C, 0, n)
    assert data[0][0] <= old and data[4][0] <= min(row[0] for row in data)
    return [n, den, j, old, descriptors, data]


def flush(panel, e, D):
    a, root, _, _, u, v = panel["controls"][1][3][1]
    n = u + v
    k = e
    den = SCALE * (n * n << e)

    def packet(M, up):
        j, r = divmod(M - 1, 1 << k)
        ans = (n.bit_length() + k + 1 + 3) * den + (k + 1) * (
            den + SCALE * (2 * (M - 1) * u * v)
        )
        for x, y in ((u, v), (v, u)):
            s, t = series((n << e) - y, n << e, k, j, up)
            ans += ((x * n << e) + r * u * v) * s + u * v * (1 << k) * t
        return ans

    out = []
    for b in (D, 2 * D):
        q, r = divmod(n, b)
        prices = []
        for up in (0, 1):
            cost = q * packet(b, up) + (packet(r, up) if r else 0)
            prices.append(cost // den)
        assert prices[0] == prices[1]
        z = prices[0] + a - panel["minimum"]
        out.append([b, q, r, prices[0], z, z + 10 * (q + int(r > 0))])
    return [root, u, v, out]


def run(times, inputs):
    hist = past(57, "calibrations_pascal")
    sets = [(j, H) for j in range(len(past(56, "missbranch"))) for H in address(j)]
    reports = []
    for i, q in [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (3, 0), (9, 0)]:
        j, H = sets[i]
        reports.append([i, q, trial(H, j, q, hist[i][q])])
    sample.cache_clear()
    pack = past(57, "calibrations_packets")
    tests = []
    for name, bits, scans in pack["scans"]:
        W = [v * 34 for v in pack["panels"][2]["prior"][: len(bits)]]
        tests.append([name, membership(W, bits, 128)[0], alphabetic(W, bits, 128)[0]])
    return {
        "runs": reports,
        "compared": tests,
        "flush": [
            flush(p, e, d)
            for p, e, d in zip(pack["panels"][1:], (7, 8), (1521, 6730), strict=True)
        ],
    }
