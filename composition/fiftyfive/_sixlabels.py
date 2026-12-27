"""Rank constraints on all retained seven-dimensional spans and eight new labels."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product

from ..fiftyfour._releasefive import all_bases, basis_products
from ..fiftyfour.common import old, past
from ..fiftythree.lift import add, decompose, normal, span, src

T = past(52, "split")["types"]
goal = old("lift")["target"]


def subspace():
    D = set()
    for _, _, t, _ in T:
        X = [u for u, _, _ in t]
        M = [src.outer(y, z) for _, y, z in t]
        for I in combinations(range(13), 6):
            rank = len(span(X[i] for i in I))
            if rank > 4:
                continue
            B = tuple(sorted(M[i] for i in range(13) if i not in I))
            b = span(B)
            key = tuple(
                normal({i: v for i, v in b.items() if i != j}, u)
                for j, u in sorted(b.items())
            )
            if key in D:
                continue
            D.add(key)
            yield B


def quotient(B, target):
    A = span(B)
    S = {0: 0}
    for m in [*target[:4], *target[5:], target[4]]:
        y = normal(A, m)
        if y:
            A[y.bit_length() - 1] = y
            S.update({w | len(S): q ^ m for w, q in S.items()})
    return S


@cache
def matrank(x):
    return len(decompose(x))


def cost(B):
    T = quotient(B, goal)
    P = basis_products(B)
    return [min(matrank(h ^ T[s]) for h in P) for s in range(1, len(T))]


@cache
def next_masks(m, k):
    return tuple(u for u in range(1, 1 << k) if not (u & m & ~(u << 1)))


def words(lows, k):
    # Insert one binary row at a time in a favorable basis. Break column
    # symmetries by putting the ones first within each residual tie.
    lower = [0, *lows]
    n = len(lower)
    pivot = [0]
    while len(pivot) < n:
        h = max(
            (i for i in range(1, n) if i not in pivot),
            key=lambda i: sum(1 << lower[j ^ i] for j in pivot),
        )
        pivot.extend([h ^ j for j in pivot])
    basis = [1 << i for i in range(n.bit_length() - 1)]
    code = {
        sum(((pivot[t] & j).bit_count() % 2) * t for t in basis): j for j in range(n)
    }

    def rec(rows, same, union):
        m = len(rows)
        if m == n:
            yield sorted(
                code[sum(((rows[t] >> j) & 1) * t for t in basis)] for j in range(k)
            )
            return
        cuts = [lower[pivot[j]] for j in range(m, m * 2)]
        for u in next_masks(same, k):
            if 2 * m == n and (u | union) != (1 << k) - 1:
                continue
            if all((v ^ u).bit_count() >= c for v, c in zip(rows, cuts)):
                yield from rec(
                    rows + [v ^ u for v in rows], same & ~(u ^ (u << 1)), union | u
                )

    yield from rec([0], (1 << k) - 2, 0)


def join(panels):
    # Eliminate unsupported columns, then join complete ordered tuples. Each
    # panel contains every permutation of every minimal decomposition.
    ans = [None] * 8
    for I, S in panels:
        axis = {row[0] for row in S}
        for j in I:
            ans[j] = axis if ans[j] is None else ans[j] & axis
            if not ans[j]:
                return "column", None
    while True:
        flag = False
        fitting = []
        for I, S in panels:
            U = [q for q in S if all(y in ans[j] for y, j in zip(q, I))]
            if not U:
                return "intersect", None
            flag |= len(S) != len(U)
            for i, j in enumerate(I):
                ans[j] = {u[i] for u in U}
            fitting.append((I, U))
        if not flag:
            break
        panels = fitting
    R = [{}]
    assigned = set()
    while panels:
        key = min(
            range(len(panels)),
            key=lambda i: (
                not any(j in assigned for j in panels[i][0]),
                len(panels[i][1]),
            ),
        )
        I, U = panels.pop(key)
        overlap = tuple(j for j in I if j in assigned)
        groups = defaultdict(list)
        for q in U:
            z = dict(zip(I, q))
            groups[tuple(z[j] for j in overlap)].append(z)
        R = [x | y for x in R for y in groups[tuple(x[j] for j in overlap)]]
        assigned.update(I)
        if not R:
            return "join", None
    return "pass", R


def process(B, rows, t):
    S = quotient(B, goal)
    P = basis_products(B)
    L = cost(B)
    A = span(B)

    @cache
    def decom(s):
        k = L[s - 1]
        return sorted(
            {
                h
                for m in P
                if matrank(m ^ S[s]) == k
                for d in all_bases(m ^ S[s])
                for h in permutations(normal(A, src.outer(*u)) for u in d)
            }
        )

    for V in rows:
        panels = []
        for s, k in enumerate(L, 1):
            if k > 3:
                continue
            I = tuple(j for j, c in enumerate(V) if (s & c).bit_count() % 2)
            assert len(I) >= k
            if len(I) == k:
                panels.append((I, decom(s)))
        status, R = join(panels)
        if status != "pass":
            t[status] += 1
            continue
        left = set(range(8)) - set(R[0])
        dims = len(span(V[j] for j in left))
        t["pass", len(left), dims] += 1
        yield V, R, left


def lift(B, options, V, R, left, t):
    # Reading off a single unknown subset twice must give the same coset.
    # If every rank test passes, lift the assigned quotient columns before
    # solving the coefficients of the seven retained terms.
    T = quotient(B, goal)
    P = basis_products(B)
    A = span(B)
    K = {s: normal(A, u) for s, u in T.items()}

    @cache
    def single(r):
        return [(r ^ u) for u in P if matrank(u ^ r) == 1]

    @cache
    def low(r):
        return min(matrank(u ^ r) for u in P)

    @cache
    def pair(r):
        return sorted(
            {
                h
                for u in P
                if matrank(u ^ r) == 2
                for q in all_bases(u ^ r)
                for h in permutations(normal(A, src.outer(*a)) for a in q)
            }
        )

    rev = {v: k for k, v in K.items()}
    J = [rev[normal(A, u)] for u in goal]
    coeff = [sum(((a & u).bit_count() % 2) << j for j, u in enumerate(J)) for a in V]
    sols = set()
    for x in R:
        H = defaultdict(set)
        for s, r in K.items():
            I = tuple(j for j in sorted(left) if (s & V[j]).bit_count() % 2)
            H[I].add(r ^ add(v for j, v in x.items() if (s & V[j]).bit_count() % 2))
        if any(len(values) > 1 for values in H.values()):
            continue
        hm = {I: next(iter(v)) for I, v in H.items()}
        assert hm[()] == 0
        if any(low(v) > len(I) for I, v in hm.items()):
            continue
        assert all(low(v) == len(I) for I, v in hm.items())
        t["valid", len(left)] += 1
        assert len(left) <= 2
        if not left:
            full = [x]
        elif len(left) == 1:
            full = [x | {j: v for (j,), v in list(hm.items())[1:]}]
        else:
            I = next(I for I, v in hm.items() if I and low(v) == 2)
            i, j = I
            full = []
            for a, b in pair(hm[I]):
                f = x | {i: a, j: b}
                full.append(f)
        for f in full:
            assert len(f) == 8
            for terms in product(*(single(f[i]) for i in range(8))):
                W = tuple((a, *decompose(y)[0]) for a, y in zip(coeff, terms))
                assert all(all(u) for u in W)
                diff = [a ^ b for a, b in zip(goal, src.tensor(W))]
                assert set(diff) <= P.keys()
                for E, products in options:
                    allterms = W + tuple(
                        (
                            sum(
                                (products[v] >> i & 1) << j for j, v in enumerate(diff)
                            ),
                            *decompose(y)[0],
                        )
                        for i, y in enumerate(E)
                    )
                    if not all(all(u) for u in allterms):
                        t["zero"] += 1
                        continue
                    assert src.tensor(allterms) == goal
                    sols.add(tuple(sorted(allterms)))
    return sols


def census():
    stats = Counter()
    solutions = set()
    rows = []
    hits = []
    for i, B in enumerate(subspace()):
        lower = cost(B)
        if len(lower) == 15:
            assert not list(words(lower, 7))
        else:
            assert len(lower) == 31
        labels = list(words(lower, 8))
        assert len({tuple(w) for w in labels}) == len(labels)
        candidates = [m for m in basis_products(B) if matrank(m) == 1]
        options = [
            (E, basis_products(E))
            for E in combinations(candidates, 7)
            if len(span(E)) == 7
        ]
        used = 0
        for V, R, gap in process(B, labels, stats):
            found = lift(B, options, V, R, gap, stats)
            if found:
                hits.append([i, V, len(R), len(found)])
                solutions.update(found)
                used += 1
        rows.append(
            [len(lower), sum(lower), len(candidates), len(options), len(labels), used]
        )
    matrank.cache_clear()
    return sorted(solutions), {
        "domains": rows,
        "counts": sorted((str(k), v) for k, v in stats.items()),
        "accept": hits,
    }
