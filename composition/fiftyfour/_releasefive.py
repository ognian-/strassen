"""The length-seven quotient calculation at the first possible release."""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, permutations, product

from ..fiftythree.lift import add, bases, decompose, normal, span, src
from ._rankblocks import coordinates


def spaces(t):
    # Enumerate annihilators of codimension-two restrictions in A.
    by_matrix = coordinates(t)
    C = {w: m for m, w in by_matrix.items()}
    old = [w for w, m in C.items() if len(decompose(m)) == 1]
    x = {0: 0}
    for i, (u, _, _) in enumerate(t):
        x.update({w | 1 << i: q ^ u for w, q in x.items()})
    kernel = sorted(w for w in x if not x[w] and w)
    assert len(kernel) == 63
    for a, b in combinations(kernel, 2):
        if b > a ^ b:
            continue
        support = [
            w for w in old if not ((a & w).bit_count() % 2 or (b & w).bit_count() % 2)
        ]
        yield (a, b), [C[t] for t in span(support).values()], [C[t] for t in support]


def basis_products(B):
    return coordinates([(1, *decompose(m)[0]) for m in B])


def quotient(B, target):
    # First take independent undeleted slices, then the distinguished one.
    A = span(B)
    S = {0: 0}
    for m in [*target[:4], *target[5:], target[4]]:
        y = normal(A, m)
        if y:
            A[y.bit_length() - 1] = y
            S.update({w | len(S): q ^ m for w, q in S.items()})
    assert len(S) == 16 and S[8] == target[4]
    return S


def codebook():
    import numpy as np

    # All coefficient multisets, with repetitions and without zero.
    M = np.array(list(combinations_with_replacement(range(1, 16), 7)), dtype="int8")
    character = np.array(
        [[(x & j).bit_count() % 2 for j in range(1, 16)] for x in range(16)],
        dtype="int8",
    )
    W = character[M].sum(axis=1, dtype="int8")
    assert len(M) == 116280 and (W.sum(axis=1) == 56).all()
    return M, W


def all_bases(m):
    D = decompose(m)
    if len(D) == 1:
        return [D]
    if len(D) == 2:
        (a, b), (c, d) = D
        return [D, [(a ^ c, b), (c, b ^ d)], [(a, b ^ d), (a ^ c, d)]]
    assert len(D) == 3
    return bases(m)


class Chart:
    def __init__(self, B, target):
        self.target = target
        self.A = span(B)
        self.P = basis_products(B)
        self.T = quotient(B, target)
        self.K = {s: normal(self.A, y) for s, y in self.T.items()}
        assert len(set(self.K.values())) == 16
        self.panel = {}
        self.lower = [
            min(len(decompose(h ^ self.T[s])) for h in self.P) for s in range(1, 16)
        ]

    def choices(self, s, k):
        if s not in self.panel:
            cols = set()
            for h in self.P:
                m = self.T[s] ^ h
                if len(decompose(m)) != k:
                    continue
                for line in all_bases(m):
                    assert add(src.outer(*a) for a in line) == m
                    cols.update(
                        permutations(normal(self.A, src.outer(*a)) for a in line)
                    )
            assert cols
            self.panel[s] = sorted(cols)
        return self.panel[s]

    def solve(self, V, W):
        # Tight readings force minimal decompositions. Intersect the
        # possible quotient columns before joining the ordered relations.
        panels = []
        ans = [None] * 7
        for s, (k, w) in enumerate(zip(self.lower, W, strict=True), 1):
            if k != w or w > 3:
                continue
            I = tuple(j for j, c in enumerate(V) if (s & c).bit_count() % 2)
            assert len(I) == k
            S = self.choices(s, k)
            panels.append((I, S))
            axis = {row[0] for row in S}  # all permutations included
            for j in I:
                ans[j] = axis if ans[j] is None else ans[j] & axis
                if not ans[j]:
                    return "column", []
        flip = True
        while flip:
            flip = False
            Y = []
            for I, S in panels:
                U = [
                    q for q in S if all(y in ans[j] for y, j in zip(q, I, strict=True))
                ]
                if not U:
                    return "block", []
                flip |= len(U) != len(S)
                for i, j in enumerate(I):
                    ans[j] = {u[i] for u in U}
                Y.append((I, U))
            panels = Y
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
                z = dict(zip(I, q, strict=True))
                groups[tuple(z[j] for j in overlap)].append(z)
            R = [x | y for x in R for y in groups[tuple(x[j] for j in overlap)]]
            assigned.update(I)
            if not R:
                return "join", []
        gap = sorted(set(range(7)) - assigned)
        assert len(gap) <= 2 and len({V[j] for j in gap}) <= 1
        good = []
        for x in R:
            H = {
                u: self.K[u] ^ add(q for j, q in x.items() if V[j] & u)
                for u in [1, 2, 4, 8]
            }
            if not gap:
                if not any(H.values()):
                    good.append((x, [], 0))
                continue
            t = V[gap[0]]
            r = H[t & -t]
            if any(H[w] != r * int(bool(w & t)) for w in H):
                continue
            low = min(len(decompose(r ^ m)) for m in self.P)
            assert low >= len(gap)
            if low == len(gap):
                good.append((x, gap, r))
        return ("accept" if good else "completion"), good

    def lift(self, q, V, full):
        # Lift the common quotient labels, then solve the old coordinates
        # independently on every slice of the original tensor.
        x, gap, d = q
        D = {z: k for k, z in self.K.items()}
        J = [D[normal(self.A, t)] for t in self.target]
        coeff = [
            sum(((a & u).bit_count() % 2) << j for j, u in enumerate(J)) for a in V
        ]
        basis = [
            (Q, basis_products(Q)) for Q in combinations(full, 8) if len(span(Q)) == 8
        ]
        menus = []
        for i, c in x.items():
            menu = [[(i, c ^ h)] for h in self.P if len(decompose(c ^ h)) == 1]
            assert menu
            menus.append(menu)
        if gap:
            # At two unassigned positions both labels coincide, so a
            # minimal unordered decomposition suffices here.
            menu = []
            for h in self.P:
                z = h ^ d
                k = len(decompose(z))
                assert k >= len(gap)
                if k == len(gap):
                    for t in all_bases(z):
                        menu.append(
                            [(j, src.outer(*a)) for j, a in zip(gap, t, strict=True)]
                        )
            menus.append(menu)
        for choices in product(*menus):
            U = tuple((coeff[i], *decompose(y)[0]) for line in choices for i, y in line)
            assert len(U) == 7
            corr = [a ^ b for a, b in zip(self.target, src.tensor(U), strict=True)]
            for Q, P in basis:
                W = U + tuple(
                    (
                        sum((P[u] >> i & 1) << j for j, u in enumerate(corr)),
                        *decompose(q)[0],
                    )
                    for i, q in enumerate(Q)
                )
                assert src.tensor(W) == self.target and all(all(t) for t in W)
                yield tuple(sorted(W))


def census(T, target):
    first = {}
    for tag, _, t, _ in T:
        first.setdefault(tag, t)
    V, W = codebook()
    records = []
    stages = Counter()
    hist = []
    answers = []
    allwords = set()
    for tag, t in sorted(first.items()):
        kinds = Counter()
        for signs, B, O in spaces(t):
            kinds[len(B)] += 1
            if len(B) < 8:
                continue
            assert len(B) == 8
            f = Chart(B, target)
            ready = (W >= f.lower).all(axis=1)
            log = Counter()
            for v, w in zip(V[ready], W[ready], strict=True):
                z = list(map(int, v))
                stage, Y = f.solve(z, w)
                log[stage] += 1
                if not Y:
                    continue
                sols = {word for q in Y for word in f.lift(q, z, O)}
                assert sols
                answers.append([len(records), tag, signs, len(O), z, len(Y), len(sols)])
                allwords.update(sols)
            stages.update(log)
            records.append([tag, signs, len(O), f.lower, sorted(log.items())])
        assert sum(kinds.values()) == 651
        hist.append(sorted(kinds.items()))
    return {
        "ranks": hist,
        "domains": records,
        "survival": sorted(stages.items()),
        "accept": answers,
    }, sorted(allwords)
