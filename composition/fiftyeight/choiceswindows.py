"""A three-record gap. Price compatibility as finite closure under whole windows."""

from collections import defaultdict, deque
from functools import cache
from itertools import combinations, permutations

from ..fiftyfive._windows import bounds
from ..fiftyfive.windoworder import table
from ..fiftyfour._clauses import Table, pack, unpack_words
from ..fiftyfour.countpanels import channels
from ..fiftyseven.choicesbase import normalized, past
from ..fiftyseven.choicesboxes import capacity


def masks(v):
    x = ((v & 1) << 1) | ((v & 2) << 2) | ((v & 4) << 3) | ((v >> 3) << 7)
    return [x | sum(((f >> j) & 1) << (2 * j) for j in range(4)) for f in range(16)]


def literal(s, v):
    return sum(int(any(not (q & t) for t in s)) << j for j, q in enumerate(masks(v)))


def triangular():
    old = past(55, "windoworder")
    T = Table()
    K = [tuple(unpack_words(row[0], 4)) for row in old["decisions"]]

    @cache
    def responses(i):
        return channels(table(K[i], T))

    @cache
    def read(i, v):
        return sum(((c >> v) & 1) << j for j, c in enumerate(responses(i)))

    bit = [
        ((1 << (1 << 14)) - 1) // ((1 << (1 << i)) + 1) << (1 << i) for i in range(14)
    ]
    directed = list(permutations(range(14), 2))

    @cache
    def changes(g, i, j):
        # On the word that loses i and gains j the shifted truth channel
        # gives the exact answer after transfer.
        if i > j:
            return changes(g, j, i) << ((1 << i) - (1 << j))
        out = 0
        for c in set(responses(g)):
            out |= c ^ (c >> ((1 << j) - (1 << i)))
        return out & bit[i] & ~bit[j]

    @cache
    def binary(i, j, k, l):
        # Two single transfers. Prefix differences take values zero,
        # one signed unit or two signed units on overlapping ranges.
        a, b = sorted((i, j))
        c, d = sorted((k, l))
        return (
            (a <= c <= d <= b or c <= a <= b <= d)
            if (i < j) == (k < l)
            else (b <= c or d <= a)
        )

    def first(ids, z):
        R = {}
        T = {}
        for i, j in directed:
            a, b, c = [changes(ids[(z + q) % 3], i, j) for q in range(3)]
            if r := a & ~(b | c):
                R[i, j] = r
            if t := b & c & ~a:
                T[i, j] = t
        for size in (3, 4):
            for (i, j), r in R.items():
                for (k, l), t in T.items():
                    if len({i, j, k, l}) != size or not binary(i, j, k, l):
                        continue
                    if v := r & t:
                        return [(v & -v).bit_length() - 1, [i, j], [k, l]]

    log = []
    for j, ids, tag, answers, *_ in old["triples"]:
        if len(set(ids)) < 3:
            continue
        usable = {m if m.bit_count() == 1 else 7 - m for m, *_ in answers if 0 < m < 7}
        for z in range(3):
            if (1 << z) in usable:
                continue
            item = first(ids, z)
            log.append([j, z, item])
            if not item:
                continue
            base, g, h = item
            W = [base] + [base ^ (1 << i) ^ (1 << j) for i, j in (g, h)]
            assert len(set(W)) == 3 and len({w.bit_count() for w in W}) == 1
            reply = [[literal([pack(q) for q in K[i]], v) for i in ids] for v in W]
            assert reply == [[read(i, v) for i in ids] for v in W]
            # Test every physical interval including both endpoint bits.
            prices = []
            for m in range(1, 8):
                out = [
                    tuple(x for i, x in enumerate(row) if (m >> i) & 1) for row in reply
                ]
                asks = []
                for l, h in combinations(range(15), 2):
                    test = [(v & ((1 << h) - (1 << l))).bit_count() for v in W]
                    if len(set(zip(test, out))) == len(set(test)):
                        asks.append([l, h])
                prices.append([m, 1 if asks else 2, asks[:1]])
            assert all(
                len({(v & ((1 << h) - (1 << l))).bit_count() for v in W}) <= 2
                for l, h in combinations(range(15), 2)
            )
            assert prices[(1 << z) - 1][1] == prices[6 - (1 << z)][1] == 1
            assert prices[6][1] == 2 and all(prices[6 - m][1] == 2 for m in usable)
            profile = next(t for t in old["groups"] if t[1] == j)
            return {
                "code": j,
                "log": log,
                "ids": ids,
                "profile": profile,
                "answers": answers,
                "missing": z,
                "words": W,
                "response": reply,
                "price": prices,
            }
    raise AssertionError("no triangular gap")


def basis(n, edges):
    # Rows are permutations indexed by jobs. A cell of the saturation
    # consists of an unrestricted current assignment and the set of
    # reachable legal assignments for this exact calendar.
    P = list(permutations(range(n)))
    legal = {i for i, q in enumerate(P) if all(q[u] < q[v] for u, v in edges)}
    M = []
    for a, b in combinations(range(n), 2):
        for d in range(1, b - a + 1):
            W = (a, b, d)
            M.append(
                [
                    frozenset(
                        j
                        for j, q in enumerate(P)
                        if all(
                            l <= y <= r
                            for y, (l, r) in zip(
                                q, (bounds(W, x) for x in p), strict=True
                            )
                        )
                    )
                    for p in P
                ]
            )
    todo = deque()
    fiber = defaultdict(set)

    def put(i, A):
        if any(B <= A for B in fiber[i]):
            return
        fiber[i] = {B for B in fiber[i] if not A < B} | {A}
        todo.append((i, A))

    for j in legal:
        put(j, frozenset({j}))
    while todo:
        i, A = todo.popleft()
        if A not in fiber[i]:
            continue
        for R in M:
            B = legal & set().union(*(R[q] for q in A))
            for j in R[i]:
                put(j, frozenset(B))
    clauses = []
    for i in sorted(fiber):
        if i in legal:
            continue
        F = {a & b for a in fiber[i] for b in fiber[i]}
        assert all(F)
        clauses.append([i, sorted(sorted(A) for A in F if not any(B < A for B in F))])
    return [[list(r) for r in P], sorted(legal), clauses]


def test_prices(P, edges, cost):
    V, _t, C = P

    def bill(p):
        return sum(cost[i][x] for i, x in enumerate(p))

    c = list(map(bill, V))
    no = [[i, J] for i, H in C for J in H if c[i] < min(c[h] for h in J)]
    violations = [
        [a, b, x, y]
        for a, b in edges
        for x, y in combinations(range(len(V[0])), 2)
        if cost[a][x] + cost[b][y] > cost[a][y] + cost[b][x]
    ]
    return [c, no, violations]


def prices():
    E = [(0, 2)]
    F = [(0, 1), (1, 2)]
    a = basis(3, E)
    b = basis(3, F)
    data = []
    for P, R in ((a, E), (b, F)):
        # Deadline on last job, and an inversion of the marginal
        # condition on 0,1 away from the globally cheapest order.
        for C in [[[0] * 3, [0] * 3, [0, 0, 1]], [[0, 2, 1], [2, 0, 1], [1, 1, 0]]]:
            data.append([R, C, test_prices(P, R, C)])
    assert data[0][-1][1] and not data[-1][-1][1] and data[-1][-1][2]
    return {"one": a, "chain": b, "test": data, "replays": capacity()}


def run(times=None, inputs=None):
    return normalized({"price": prices(), "three": triangular()})
