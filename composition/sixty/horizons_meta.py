"""One common product after all exterior leaves. A third paid rank flag."""

from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement, product

from ..fiftynine.addressjets import old
from ..fiftynine.countspace import solve, span


def allocation(t, p):
    labels, R = old(59, "countspace")["ledgers"][int(t == 3)]

    def comps(n, k):
        if k == 1:
            if n >= 0:
                yield (n,)
            return
        for i in range(n + 1):
            for row in comps(n - i, k - 1):
                yield (i, *row)

    for leaves in combinations_with_replacement(range(4), p):
        a, b, c, d = part = [leaves.count(i) for i in range(4)]

        def gen(a=a, b=b, c=c, d=d):
            if t == 0:
                for e in range(2):
                    yield (
                        1 - e,
                        e,
                        1 + a + b,
                        e,
                        1 + a + c,
                        0,
                        a + e,
                        1 - e,
                        0,
                        1 + b + d,
                        1 + b - e,
                        1 + c + d,
                        1 + c - e,
                        d + e,
                        2 + p,
                    )
                return
            for x in range(3 + p):
                for y in range(x + 1):
                    w = 2 * (x - y) - 2 * c
                    if (
                        min(
                            w,
                            4 - w,
                            2 + p - x,
                            2 + a + 2 * c + d - x,
                            2 - 2 * x + y + a + 2 * c + d,
                            x + b - c,
                        )
                        < 0
                    ):
                        continue
                    for i, j, z in product(
                        range(w + 1),
                        range(5 - w),
                        comps(2 * (x - y) + a + 2 * b + d, 5),
                    ):
                        yield (
                            i,
                            j,
                            2 + p - x,
                            4 - w - j,
                            2 + a + 2 * c + d - x,
                            z[0],
                            2 - 2 * x + y + a + 2 * c + d,
                            w - i,
                            z[1],
                            x + b - c,
                            z[2],
                            x,
                            z[3],
                            y,
                            z[4],
                        )

        for z in gen():
            row = [z[i - 1] for i in labels] + part + [-1]
            assert sum(z) == 10 + 4 * p and all(
                sum(x * y for x, y in zip(row, L, strict=True)) == 0 for L in R
            )
            yield leaves, z


def scalar(q):
    return [int((q & i).bit_count() % 2) for i in range(16)]


def skew(q):
    axis = (q & -q).bit_length() - 1

    def apply(i):
        if i >> axis & 1:
            i ^= q
        x = (i & ((1 << axis) - 1)) | ((i >> (axis + 1)) << axis)
        a, b, c = (x >> j & 1 for j in range(3))
        return [2 * c + 4 * b, c + 4 * a, b + 2 * a]

    return [apply(i) for i in range(16)]


def target(t, leaves):
    n = 2 * (3 + len(leaves))
    m = n + len(leaves)
    T = [[0] * m for j in range(m)]
    for i in range(0, n, 2):
        for j, k in product(range(2), repeat=2):
            T[i + j][i + k] = 1 << (2 * j + k)
    T[2][0] = 1 << t
    for i, r in enumerate(leaves, n):
        T[i][i] = 1 << r
    return T


def colrep(M):
    return [
        sum((int(c) & 1) << i for i, c in enumerate(row))
        for row in zip(*M, strict=True)
    ]


def scalar_probe(T, leaves, q):
    f = scalar(q)
    n = len(T) - len(leaves)
    left = right = (1 << n) - 1
    for i, r in enumerate(leaves, n):
        if not q >> (r ^ 1) & 1:
            left |= 1 << i
        if not q >> (r ^ 2) & 1:
            right |= 1 << i
    M = [
        [(f[x] if (left >> i & right >> j & 1) else 0) for j, x in enumerate(row)]
        for i, row in enumerate(T)
    ]
    W = span(colrep(M))
    V = span(colrep(list(zip(*M, strict=True))))
    return left, right, len(W), W, V


def alt_probe(T, leaves, q):
    L = skew(q)
    n = len(T) - len(leaves)
    broad = [1, 2, 4]

    def killed(i):
        return (
            [
                q0
                for q0 in range(1, 8)
                if not any((q0 & x).bit_count() & 1 for x in L[1 << i])
            ]
            if L[1 << i] != [0, 0, 0]
            else broad
        )

    left = [broad] * n + [killed(r ^ 1) for r in leaves]
    right = [broad] * n + [killed(r ^ 2) for r in leaves]
    P = [(i, r) for i, X in enumerate(left) for r in X]
    Q = [(i, r) for i, X in enumerate(right) for r in X]

    def slice(i, r, z):
        return (
            sum(
                ((c & r).bit_count() & 1) << j for j, c in enumerate(L[i]) if z >> j & 1
            ).bit_count()
            & 1
        )

    M = [sum(slice(T[i][j], r, z) << a for a, (i, r) in enumerate(P)) for j, z in Q]
    return L, len(span(M)), P, Q, M


@lru_cache(None)
def probes(t, leaves):
    T = target(t, leaves)
    return (
        {q: scalar_probe(T, leaves, q) for q in range(1, 16)},
        {q: alt_probe(T, leaves, q) for q in range(1, 16)},
    )


def slack(t, leaves, z):
    W, H = probes(t, leaves)
    return (
        {
            q: sum(c for c, i in zip(z, scalar(q)[1:], strict=True) if i) - a[2]
            for q, a in W.items()
        },
        {q: 2 * (sum(z) - z[q - 1]) - a[1] for q, a in H.items()},
    )


@lru_cache(None)
def oddmask(n, pattern):
    # Bit j says whether j has odd dot product with pattern.
    if not pattern:
        return 0
    bit = pattern & -pattern
    return oddmask(n, pattern - bit) ^ (
        ((1 << (1 << n)) - 1) // ((1 << bit) + 1) << bit
    )


def tests(t, leaves):
    W, H = probes(t, leaves)
    N = 6 + 3 * len(leaves)
    full = (1 << (1 << N)) - 2
    # Change basis simultaneously among the intact exterior blocks.
    forms = [
        a + (b << 4) + (c << (N - len(leaves)))
        for a, b, c in product(range(16), (0, 1, 2, 3, 9), range(1 << len(leaves)))
        if a or b or c
    ]
    vpass = {}
    for q, (_, r, _, _, V) in W.items():
        vpass[q] = sum(1 << j for j in range(1, 1 << N) if solve(V, j & r) >= 0)

    @lru_cache(None)
    def scalarcut(q, u, d):
        l, r, _, B, _ = W[q]
        x = solve(B, u & l)
        if d == 1:
            return full if x >= 0 else vpass[q]
        return oddmask(N, x & r) & vpass[q] if x >= 0 else 0

    @lru_cache(None)
    def terms(q, s):
        L, _base, P, Q, M = H[q]
        # Three nonzero columns of the rank-two cross operator in one plane.
        c = list(dict.fromkeys(x for x in L[s] if x))[:2]
        assert len(c) == 2
        d = [
            sum((x != 0 and x != c[1 - k]) << i for i, x in enumerate(L[s]))
            for k in (0, 1)
        ]
        assert all(
            (c[0] if d[0] >> j & 1 else 0) ^ (c[1] if d[1] >> j & 1 else 0) == L[s][j]
            for j in range(3)
        )
        A = span(M)
        B = span(
            [sum((x >> k & 1) << j for j, x in enumerate(M)) for k in range(len(P))]
        )

        def columns(Z, cols):
            return [
                [
                    sum(
                        ((a & x).bit_count() % 2) << j
                        for j, (i, x) in enumerate(Z)
                        if i == k
                    )
                    for k in range(N)
                ]
                for a in (*cols, cols[0] ^ cols[1])
            ]

        def linear(vals):
            Z = [0]
            for z in vals:
                Z.extend([w ^ z for w in Z])
            return Z

        V = columns(Q, d)
        U = columns(P, c)

        # Image membership is a linear test. A failed component of the
        # triangular solve contributes one equation on v.
        def allowed(base, col):
            R = {}
            for i, y in enumerate(col):
                while y:
                    k = y.bit_length() - 1
                    if k in base:
                        y ^= base[k][0]
                    else:
                        R[k] = R.get(k, 0) ^ (1 << i)
                        y ^= 1 << k
            g = full
            for z in R.values():
                g &= ~oddmask(N, z)
            return g

        passes = [allowed(B, vals) for vals in V]
        # Encode Ku and Kv by an ordered basis in the plane.
        groups = {(1, 2): passes[0] & passes[1]}
        for k, r in enumerate(passes, 1):
            groups[k,] = r & ~groups[1, 2]
        groups[()] = full & ~(passes[0] | passes[1] | passes[2])
        return A, V, U, groups

    def prodmask(q, s, u, cap):
        A, V, U, groups = terms(q, s)
        z = []
        for i, col in enumerate(U, 1):
            y = 0
            for k, x in enumerate(col):
                if u >> k & 1:
                    y ^= x
            a = solve(A, y)
            if a >= 0:
                z.append((i, a))
        z = z[:2]
        out = 0
        for base, sets in groups.items():
            if not sets:
                continue
            left = cap - 4 + len(z) + len(base)
            if left < 0:
                continue
            if left >= min(len(z), len(base)):
                out |= sets
                continue
            cells = []
            for j in base:
                for i, y in z:
                    p = sum(
                        ((x & y).bit_count() & 1) << k for k, x in enumerate(V[j - 1])
                    )
                    cells.append(oddmask(N, p) ^ ((i & j).bit_count() % 2 * full))
            if left == 0:
                for x in cells:
                    sets &= ~x
            else:
                a, b, c, d = cells
                sets &= ~((a & d) ^ (b & c))
            out |= sets
        return out

    def attempt(z, g, h, *, gather=False):
        def demand(s):
            scal = sorted(
                (d, q) for q, d in g.items() if d < 2 and (q & s).bit_count() % 2
            )
            alt = sorted((d, q) for q, d in h.items() if q != s and d < 4)
            return scal, alt

        def weight(s):
            a, b = demand(s)
            return -sum(2 - d for d, q in a) - sum(4 - d for d, q in b)

        good = []
        for s in sorted([i + 1 for i, c in enumerate(z) if c], key=weight):
            a, b = demand(s)
            tally = [0] * (1 + len(b))
            pools = []
            for u in forms:
                m = full
                for d, q in a:
                    m &= scalarcut(q, u, d)
                    if not m:
                        break
                tally[0] += m.bit_count()
                for j, (d, q) in enumerate(b, 1):
                    if m:
                        m &= prodmask(q, s, u, d)
                    tally[j] += m.bit_count()
                if m and gather:
                    pools.append((u, m))
                elif m:
                    good.append([s, u, (m & -m).bit_length() - 1])
                    break
            else:
                if gather and pools:
                    good.append((s, pools))
                    continue
                return {"fail": s, "scalar": a, "alternating": b, "tally": tally}
        return {"candidates": good}

    return attempt


def checkslot(t, leaves, z, s, u, v):
    # Independent subtraction without preimages for archived survivors.
    W, H = probes(t, leaves)
    g, h = slack(t, leaves, z)
    for q, (l, r, d, _, _) in W.items():
        if not (s & q).bit_count() % 2:
            continue
        T = target(t, leaves)
        M = [
            [
                (
                    int(bool((q & x).bit_count() % 2) ^ bool(u >> i & v >> j & 1))
                    if (l >> i & r >> j & 1)
                    else 0
                )
                for j, x in enumerate(row)
            ]
            for i, row in enumerate(T)
        ]
        if len(span(colrep(M))) > d + g[q] - 1:
            return False
    for q, (L, d, P, Q, M) in H.items():
        if q == s:
            continue
        C = []
        for (j, a), base in zip(Q, M, strict=True):
            z = 0
            if v >> j & 1:
                for k, x in enumerate(L[s]):
                    if a >> k & 1:
                        z ^= x
            C.append(
                base
                ^ sum(
                    ((x & z).bit_count() % 2) << k
                    for k, (i, x) in enumerate(P)
                    if u >> i & 1
                )
            )
        if len(span(C)) > d + h[q] - 2:
            return False
    return True


def slots(t, p):
    by = Counter()
    runs = {}
    cases = []
    for leaves, z in allocation(t, p):
        by[leaves, 0] += 1
        g, h = slack(t, leaves, z)
        if min(g.values()) < 0:
            continue
        by[leaves, 1] += 1
        if min(h.values()) < 0:
            continue
        by[leaves, 2] += 1
        if leaves not in runs:
            runs[leaves] = tests(t, leaves)
        verdict = runs[leaves](z, g, h)
        if "candidates" in verdict:
            by[leaves, 3] += 1
        cases.append([leaves, z, verdict])
    return {
        "counts": [
            [q, *[by[q, i] for i in range(4)]] for q in sorted({s for s, j in by})
        ],
        "cases": cases,
    }


def third():
    # Keep the first published or-bit and compute the exact cost beyond it.
    data = [
        (v, w)
        for v, w in old(56, "rankflag")["masses"]
        if all(v[:5]) and v[1] != 1 and v[2] != 1
    ]
    accept = sum(1 << i for i, (v, w) in enumerate(data) if all(v))
    full = (1 << len(data)) - 1
    cuts = {}
    for j in range(5):
        for k in range(1, 8):
            m = sum(1 << i for i, (v, w) in enumerate(data) if k >> (v[j] - 1) & 1)
            if m and m != full:
                cuts[m] = (j + 1, k)

    @lru_cache(None)
    def mass(x):
        return sum(w for i, (v, w) in enumerate(data) if x >> i & 1)

    def prune(L):
        # lower convex envelope of (w,b), number of later flags and ordinary cost
        P = []
        for x, y in sorted(set(L)):
            if P and (P[-1][0] == x or P[-1][1] <= y):
                continue
            while len(P) > 1:
                a, b = P[-2]
                c, d = P[-1]
                if (b - d) * (x - c) > (c - a) * (d - y):
                    break
                P.pop()
            P.append((x, y))
        return P

    @lru_cache(None)
    def cost(S, r):
        n = mass(S)
        if not S & accept or not S & ~accept:
            return [(0, 0)]
        L = [(0, n)]
        if r:
            for m in cuts:
                if not S & m or not S & ~m:
                    continue
                for (a, b), (x, y) in product(cost(S & m, r - 1), cost(S & ~m, r - 1)):
                    L.append((a + x + n, b + y))
        return prune(L)

    return [cost(full, h) for h in range(3)]


def run():
    return {"zero": slots(0, 2), "three": slots(3, 1), "flags": third()}
