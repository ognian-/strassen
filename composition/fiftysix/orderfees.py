"""When frozen comparisons fail on actual compiler intervals."""

from collections import Counter
from itertools import combinations

from ..fiftyfour._excess import replay
from ..fiftythree._cut import check, source
from ..fortyseven.common import past


def states(S, p, L, X, bill):
    H = {0: X}
    D = {0: 0}
    parents = {}
    for m in range(1, 1 << len(L)):
        pred = []
        for i, (l, a, b, x, y) in enumerate(L):
            v = m ^ (1 << i)
            if not m >> i & 1 or v not in H:
                continue
            V = H[v]
            if any(not q & x or q & y for q in V[l][a : b + 1]):
                continue
            A = [z.copy() for z in V]
            for j in range(a, b + 1):
                A[l][j] ^= x | y
            pred.append((v, i))
            if m in H:
                assert H[m] == A
                continue
            H[m] = A
            D[m] = sum(check(S, j, p, z) - bill[j] for j, z in enumerate(A))
        parents[m] = pred
    U = H[(1 << len(L)) - 1]
    assert all(not y & ~x for x, y in zip(*U, strict=True))
    return D, parents


def analyze(S, p, L, X, bill, h, read=None):
    D, P = states(S, p, L, X, bill)
    prefixes = {0: {()}}
    for m in range(1, 1 << len(L)):
        if m not in D or D[m] > h:
            continue
        if read and m.bit_count() == read[0] and D[m] != read[1]:
            continue
        prefixes[m] = {(*w, i) for v, i in P[m] for w in prefixes.get(v, ())}
    n = len(L)
    V = prefixes[(1 << n) - 1]
    groups = []
    swaps = set()
    unseen = set(V)
    while unseen:
        root = min(unseen)
        g = [root]
        unseen.remove(root)
        for w in g:
            for j in range(n - 1):
                v = w[:j] + w[j : j + 2][::-1] + w[j + 2 :]
                if v in V:
                    swaps.add(tuple(sorted(w[j : j + 2])))
                if v in unseen:
                    g.append(v)
                    unseen.remove(v)
        groups.append(g)
    frozen = [
        (j, k)
        for j, k in combinations(range(n), 2)
        if (j, k) not in swaps
        and len({w[0].index(j) < w[0].index(k) for w in groups}) > 1
    ]
    return {
        "size": len(V),
        "components": sorted(Counter(map(len, groups)).items()),
        "frozen": frozen,
        "adjacent": len(swaps),
        "last": sorted({tuple(sorted(w[-2:])) for w in V}),
    }


def old(S, P, previous, starts):
    trial = next(q for q in previous if q["id"][:2] == [1, 3])
    item = trial["splits"][4]
    L = [(l, a, b, 1 << x, 1 << y) for l, a, b, x, y in item["moves"]]
    K = starts[1]["cases"][4]
    extra = [(1, 5, 8, 1 << x, 1 << y) for x, y in [(48, 28), (28, 48)]]
    return [analyze(S, P[4], w, K["paths"], K["bills"], 1) for w in [L, L + extra]]


def instance(S, P, j, starts, tests):
    K = starts[0]["cases"][j + 1]
    q = tests[0][j + 1]["tests"][0][-1][1]
    p = P[j + 1]
    v = []
    for l, a in enumerate(K["paths"]):
        z, ledger = replay(S, l, p, K["bills"][l], a, q[l])
        assert ledger[-1] == 0
        v.append(z)
    assert all(not y & ~x for x, y in zip(*v, strict=True))
    return p, K["bills"], v


def panel(S, p, bill, X, moves):
    L = [(l, a, b, 1 << x, 1 << y) for l, a, b, x, y in moves]
    fees, _ = states(S, p, L, X, bill)
    for m in range(64):
        assert fees[m] == sum([0, 2, 2, 1][(m >> j) & 3] for j in range(0, 6, 2))
    return {
        "moves": moves,
        "bills": bill,
        "initial": X,
        "reserve": [analyze(S, p, L, X, bill, h) for h in range(4, 7)],
        "read": analyze(S, p, L, X, bill, 6, (4, 2)),
    }


def run(times, inputs):
    programs = source()
    _, _, S, P = next(programs)
    starts = past(53, "compiler")
    tests = past(54, "portcuts")
    p, bill, v = instance(S, P, 6, starts, tests)
    witness = panel(
        S,
        p,
        bill,
        v,
        [
            (1, u, w, x, y)
            for i, j, x, y in [(2, 4, 14, 3), (6, 8, 14, 48), (10, 12, 50, 48)]
            for u, w in [(i, i), (i + 1, j)]
        ],
    )
    p, bill, v = instance(S, P, 7, starts, tests)
    n = len(S)
    compound = panel(
        S * 3,
        p,
        [3 * b for b in bill],
        [z * 3 for z in v],
        [
            (0, a + t, b + t, x, 35)
            for t in range(0, 3 * n, n)
            for a, b, x in [(31, 32, 8), (33, 35, 14)]
        ],
    )
    _, _, S, P = next(programs)
    return {
        "single": witness,
        "three": compound,
        "temporary": old(S, P, past(55, "editsquare")["cases"], starts),
    }
