"""Output cuts of the compulsory mark family. All masks are vertex-local."""

from collections import Counter, defaultdict
from functools import cache

from ..fiftythree._loads import packed, union
from ..fiftythree.barriers import loads
from ..fiftythree.lineage import build, indices


@cache
def setup(s, d):
    B, M = local(s, d)
    A = tuple(sorted(set(B)))
    D = [minimum(A, M, p) for p in range(1 << d)]
    for p, (x, S) in enumerate(D):
        assert metric(A + M, S | (p << len(A))) == x
        assert all(not S & ~T for r, (y, T) in enumerate(D) if not p & ~r)
    return A, M, D


@cache
def local(side, d):
    E = [(i, 0) if side else (0, i) for i in range(d)]
    T, M, _C = build(E)

    def ms(z):
        x = packed(z, 2 * d)
        return sum((x >> (12 * (2 * k + side)) & 4095) << (12 * k) for k in range(d))

    marks = tuple(ms(M[e]) for e in range(d))
    locals_ = tuple(ms(z) for x, y, z in T if z not in M.values() and ms(z))
    return locals_, marks


def minimum(A, M, S):
    n = len(A)
    m = len(M)
    N = n + m
    G = defaultdict(dict)

    def add(i, j, v):
        G[i][j] = v
        G[j][i] = 0

    L = union(A + M)
    for x in indices(L):
        a = N + x * 2
        b = a + 1
        add(a, b, 1)
        for i, t in enumerate(A + M):
            if t >> x & 1:
                add(i, a, 100)
                add(b, i, 100)
    for i in range(m):
        if S >> i & 1:
            add(-1, n + i, 100)
        else:
            add(n + i, -2, 100)
    val = 0
    while True:
        seen = {-2: None}
        Q = [-2]
        for i in Q:
            for j in G[i]:
                if j not in seen and G[j][i]:
                    seen[j] = i
                    Q.append(j)
            if -1 in seen:
                break
        if -1 not in seen:
            break
        i = -1
        while i != -2:
            j = seen[i]
            G[i][j] -= 1
            G[j][i] += 1
            i = j
        val += 1
    return val, sum(1 << j for j in range(n) if j not in seen)


def metric(A, p):
    return (
        union(A[i] for i in range(len(A)) if p >> i & 1)
        & union(A[i] for i in range(len(A)) if not p >> i & 1)
    ).bit_count()


def ports(E):
    G = {}
    H = []
    for i, (l, r) in enumerate(E):
        H.append([(v, len(G.setdefault(v, []))) for v in [(0, l), (1, r)]])
        for v, k in H[-1]:
            G[v].append(i)
    return H, G


def guide(A, X, Y, cap, node_limit=3000):
    L = tuple(A[i] for i in indices(Y & ~X))
    left = union(A[i] for i in indices(X))
    right = union(A[i] for i in range(len(A)) if not Y >> i & 1)
    assert not X & ~Y
    total = set()

    @cache
    def rec(z):
        if len(total) > node_limit:
            return None
        total.add(z)
        N = [t for t in L if t & ~z]
        if not N:
            return ()
        options = {}
        for k, t in enumerate(N):
            r = z | t
            if r in options:
                continue
            remaining = right | union(N[:k] + N[k + 1 :])
            before = (r & remaining).bit_count()
            if before > cap:
                continue
            q = tuple(u for u in N if u != t and not u & ~r)
            later = right | union(u for u in N if u & ~r)
            options[r] = (
                (r & later).bit_count(),
                before,
                -len(q),
                -t.bit_count(),
                k,
                (t, *q),
            )
        for r in sorted(options, key=options.get):
            w = rec(r)
            if w is not None:
                return options[r][-1] + w
        return None

    R = tuple(t for t in L if not t & ~left)
    if (left & (union(L) | right)).bit_count() > cap:
        return None
    Q = rec(left)
    if Q is None:
        return None
    ans = R + Q
    assert sorted(ans) == sorted(L)
    return ans


def repeat(B, seq):
    F = Counter(B)
    return tuple(x for x in seq for _ in range(F[x]))


def solve(E, ask):
    H, G = ports(E)
    F = {0: (0, ())}
    for p in range(1, 1 << len(E)):
        masks = {
            v: sum((p >> k & 1) << j for j, k in enumerate(I)) for v, I in G.items()
        }
        fee = {v: setup(v[0], len(I))[2][masks[v]][0] for v, I in G.items()}
        peak = sum(fee.values())
        R = []
        for i in indices(p):
            q = p ^ 1 << i
            rest = peak - sum(fee[v] for v, t in H[i])
            val = ask(*[(v[0], len(G[v]), masks[v] ^ (1 << t), t) for v, t in H[i]])
            R.append((max(F[q][0], val + rest), F[q][1] + (i,)))
        F[p] = min(R)
    return F[(1 << len(E)) - 1]


@cache
def anchor(s, d, p, t):
    # A short local order, connecting the two maximal minimum cuts.
    # A repeated support is reinserted at the chosen issue position.
    A, M, D = setup(s, d)
    X, Y = D[p][1], D[p | 1 << t][1]
    B = local(s, d)[0]
    offset = len(A)
    full = A + M
    w = X | (p << offset)
    z = Y | ((p | 1 << t) << offset)
    prefix = repeat(B, [A[i] for i in indices(X)]) + tuple(M[i] for i in indices(p))
    suffix = repeat(B, [a for j, a in enumerate(A) if not Y >> j & 1]) + tuple(
        M[i] for i in range(d) if i != t and not p >> i & 1
    )
    # Choose the mark position explicitly. The same mask may also occur
    # among locals. Keep these roles separate.
    V = [X, Y]
    best = None
    for v in sorted(set(V)):
        a = v | (p << offset)
        b = a | (1 << (offset + t))
        parts = []
        for i, j in [(w, a), (b, z)]:
            lower = max(metric(full, i), metric(full, j))
            for bound in range(max(lower, 8 * d - 6), 12 * d + 1):
                q = guide(full, i, j, bound, 200)
                if q is not None:
                    parts.append(repeat(B, q))
                    break
            else:
                raise AssertionError
        L, R = parts
        seq = prefix + L + (M[t],) + R + suffix
        assert sorted(seq) == sorted(B + M)
        l = len(prefix)
        r = l + len(L)
        f = list(loads(seq))
        profile = (max(f[l : r + 1]), max(f[r + 1 : r + 2 + len(R)]), f[r], f[r + 1])
        assert f[l] == D[p][0] and f[r + 1 + len(R)] == D[p | 1 << t][0]
        record = (max(profile), profile, L, R)
        if best is None or record < best:
            best = record
    return best
