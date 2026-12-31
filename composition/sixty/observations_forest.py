"""Thirteen pairs with unknown calibration. Exact finite part of the proof."""

from collections import Counter
from itertools import combinations as choose
from itertools import permutations, product

from ..fortyseven.common import past

N = range(6)
E = list(choose(N, 2))
F = list(choose(N, 4))


def parts(n):
    if n == 1:
        yield (0,)
        return
    for a in parts(n - 1):
        for j in range(max(a) + 2):
            yield a + (j,)


P = [a for a in parts(6) if max(a) > 0]
assert len(P) == 202


def patterns(k, m=2):
    G = [x + y for x in permutations(range(k)) for y in permutations(range(k, 6))]

    def normal(f, p):
        return tuple(sorted(tuple(sorted((p[i], p[j]))) for i, j in f))

    return Counter(
        min(normal(f, p) for p in G)
        for f in choose(E, m)
        if m == 2 or len(set(sum(f, ()))) == 6
    )


def product_signs(k, low, v):
    if k == 5:
        return (0,)
    a, b = sorted(v[k:])
    if not low and a == b:
        return (a,)
    if low:
        if b <= 0 and a == -3:
            return (-1,)
        if a >= -1 and b >= 0:
            return (1,)
    return (-1, 0, 1)


def produce(k, low, f):
    # r_i=D'_ii/D_ii. If bases differ, -3, -1, 0, 1 denote
    # r<h, h<r<1, r=1, r>1 where h=L/L'. The common raw axes have r=h.
    signs = (-3, -1, 0, 1) if low else (-1, 1)
    u = -2 if low else 0
    for extra in product(signs, repeat=6 - k):
        v = (u,) * k + extra
        for s in product_signs(k, low, v):
            ratios = [u if j < k else v[j] if i < k else s for i, j in E]
            e0 = [ij for ij, r in zip(E, ratios, strict=True) if ij not in f and r < 0]
            e1 = [ij for ij, r in zip(E, ratios, strict=True) if ij not in f and r > 0]
            regs = [
                ij for ij, r in zip(E, ratios, strict=True) if ij not in f and r == 0
            ]
            old = [a for a in P if all(a[i] == a[j] for i, j in e0)]
            new = [b for b in P if all(b[i] == b[j] for i, j in e1)]
            for a, b in product(old, new):
                if all((a[i] == a[j]) == (b[i] == b[j]) for i, j in regs):
                    yield a, b, v, s


def tests(k, low, f, a, b, v):
    if not low and k == 5 and len(f) == 2:
        assert any(j >= k for i, j in f)
        f = tuple(ij for ij in f if ij[1] >= k)

    def ok(i, j):
        return (min(i, j), max(i, j)) not in f

    def intact(z):
        return all(ok(i, j) for i, j in choose(z, 2))

    S = set()
    switches = set()
    edges = set()
    for Z in F:
        U = [x for x in Z if x < k]
        T = [x for x in Z if x >= k]
        if low and not T and intact(U):
            S.add(Z)
        if not low and len(T) == 1 and intact(U):
            z = T[0]
            A, B = (a, b) if v[z] > 0 else (b, a)
            G = [i for i in U if ok(z, i)]
            if len(G) == 3 or (
                len(G) >= 2
                and (
                    all(A[z] != A[i] for i in U)
                    or all(A[z] != A[i] and B[z] != B[i] for i in U if i not in G)
                )
            ):
                S.add(Z)
        if low and len(T) == 2 and intact(Z):
            z, w = T
            if (
                a[z] != a[w]
                and b[z] != b[w]
                and (
                    all(a[z] != a[i] and b[w] != b[i] for i in U)
                    or all(b[z] != b[i] and a[w] != a[i] for i in U)
                )
            ):
                switches.add(Z)
        # Equality of two intact pair products is impossible at a strict cut.
        for j in Z[1:]:
            left = (Z[0], j)
            right = tuple(i for i in Z if i not in left)
            if not ok(*left) or not ok(*right):
                continue
            if all(a[u] != a[w] for u in left for w in right) and (
                low or any(b[u] == b[w] for u in left for w in right)
            ):
                S.add(Z)
            if (
                not low
                and all(b[u] != b[w] for u in left for w in right)
                and any(a[u] == a[w] for u in left for w in right)
            ):
                S.add(Z)
    if len(S) > 2:
        return S, edges, switches
    for R in choose(N, 3):
        evidence = []
        for z in N:
            if z in R:
                continue
            i = next((i for i in R if i < k and ok(z, i)), None)
            if i is None:
                continue
            old = any(a[z] == a[j] for j in R if i != j)
            new = any(b[z] == b[j] for j in R if i != j)
            if not old or not new:
                A = tuple(sorted((*R, z)))
                sign = int(new) - int(old)
                evidence.append((A, sign))
                if low and max(R) < k and intact(R) and sign <= 0:
                    S.add(A)
        for (r, t), (u, w) in choose(evidence, 2):
            if t != w:
                edges.add((r, u))
    return S, edges, switches


def can_hide(S, edges):
    if len(S) > 2:
        return False
    if not edges:
        return True
    return any(
        S <= set(X) and all(u in X or v in X for u, v in edges) for X in choose(F, 2)
    )


def classify(k, low, f):
    cuts = Counter()
    residual = []
    for a, b, v, s in produce(k, low, f):
        S, edges, switches = tests(k, low, f, a, b, v)
        if len(S) > 2:
            cuts["single"] += 1
        elif not can_hide(S, edges):
            cuts["joint"] += 1
        elif not can_hide(S | switches, edges):
            cuts["swap"] += 1
        else:
            if not low:
                assert k == 4 and f == ((0, 4), (0, 5))
                residual.append([a, b, v, s, sorted(S)])
                cuts["incident"] += 1
                continue
            if len(f) == 3:
                assert low and k == 4 and f == ((0, 1), (2, 3), (4, 5))
                spectator = next(
                    (
                        x
                        for x in (4, 5)
                        if a.count(a[x]) == b.count(b[x]) == 1 and v[x] == 0
                    ),
                    None,
                )
                if spectator is not None:
                    cuts["dual5"] += 1
                else:
                    assert all(
                        a[u] != a[x] and b[u] != b[x] and v[x] == 0
                        for u in range(4)
                        for x in (4, 5)
                    )
                    cuts["dual4"] += 1
                residual.append([a, b, v, s, spectator])
                continue
            assert low and k == 4 and f == ((0, 1), (4, 5)) and a == b
            assert len(S) == 2
            (outside,) = [i for i in (4, 5) if a.count(a[i]) == 1]
            hub = 9 - outside
            assert a.count(a[hub]) == 5 and v[outside] == 0
            P = (1, 2, 3)
            assert all(
                tuple(sorted((outside, hub, i, j))) not in S for i, j in choose(P, 2)
            )
            assert tuple(sorted((*P, hub))) not in S
            payload = [a, b, v, s, sorted(S), outside, hub]
            residual.append(payload)
            cuts["condition"] += 1
    return dict(cuts), residual


def run():
    data = []
    for k in (4, 5):
        for f, size in sorted((patterns(k) + patterns(k, 3)).items()):
            fixed, hidden = (classify(k, low, f) for low in (False, True))
            data.append([k, f, size, fixed, hidden])
    old = past(57, "observations")["rdic"]["forest"]["swap"]
    assert list(map(len, old)) == [2, 0, 8]
    return {"cases": data, "swap": old, "new_swap": crossing(), "dual": dual()}


def crossing():
    from fractions import Fraction as Q
    from itertools import permutations

    def det(M, I):
        return sum(
            (-1) ** sum(x > y for x, y in choose(p, 2))
            * prod(M[i][j] for i, j in zip(sorted(I), p, strict=True))
            for p in permutations(I)
        )

    from math import prod

    C = [[Q(i == j) for j in N] for i in N]
    C[0][0] = Q(35, 31)
    C[5][5] = Q(31, 32)
    C[0][5] = C[5][0] = Q(1, 4)
    for i, j in choose(range(1, 5), 2):
        C[i][j] = C[j][i] = Q(1, 4 if j == 4 else 16)
    D = [[x + (i == j) for j, x in enumerate(r)] for i, r in enumerate(C)]
    assert all(det(C, list(range(j))) > 0 for j in range(1, 7))
    swap = (0, 1, 2, 3, 5, 4)
    data = []
    for n in (1, 2, 4):
        rows = []
        for I in choose(N, n):
            x = det(D, I)
            y = det(D, sorted(swap[j] for j in I))
            if x != y:
                rows.append([I, str(x), str(y)])
        data.append(rows)
    assert [len(r) for r in data] == [2, 2, 2]
    return {"C": [[str(x) for x in r] for r in C], "delta": data}


def dual():
    # Every error pattern on the five complementary singletons/pairs.
    U = set(range(4))
    V = tuple(range(5))
    off = [tuple(sorted(set(V) - set(x))) for x in ((0, 1), (2, 3))]
    triples = [S for S in choose(V, 3) if S not in off]
    counts = Counter()
    for n in range(3):
        for bad in choose([(i,) for i in V] + list(choose(V, 2)), n):
            hit = [sum(set(A) <= set(T) for A in bad) for T in triples]
            if n:
                assert 1 in hit
            if 0 not in hit:
                assert n == 2 and all(len(A) == 1 and A[0] in U for A in bad)
            counts[n, hit.count(0), hit.count(1)] += 1
    return [[*k, v] for k, v in sorted(counts.items())]
