"""One fixed lookup for eight endpoint banks. Count labels independently of policies."""

from collections import Counter
from itertools import combinations, product

from ..sixty.observations_reports import blocks, endpoints, past, policy, spine, verify
from .observations import emit


def banks():
    G = spine()
    E = {}
    for head, q, k, rows, S, d, _ in past(60, "observations_reports")["menus"]:
        for s, y in rows:
            if (s, y) not in E:
                E[s, y] = endpoints(G, 428 * s, y)
        keys = [j for j in range(18750) if bool(j % 5) == bool(k & 1)]
        if k >= 2:
            keys.reverse()
        ids = [
            j
            for i, j in enumerate(keys)
            if i >= len(keys) // 2
            and (q or (len(keys) - 1 - i if k >= 2 else i) % 5 == 3)
        ]
        A = [tuple(E[s, y][j] for s, y in rows) for j in ids]
        yield head, q, d, S, ids, A


ONE = (108, 115, 141, 164, 200, 285, 322, 398, 521, 535)
TWO = (10, 135, 233, 291, 293)
LEFT = (0, 1, 2, 6)
RIGHT = (3, 4, 5, 7)


def digits(w):
    while w:
        i = w & -w
        yield i.bit_length() - 1
        w -= i


def mask(bits):
    return sum(1 << j for j in set(bits))


def tokenpair(x, y):
    # First and second active labels in one residue cost one each.
    a, b = x % 429, y % 429
    return mask((a, b if a != b else a + 429))


def trials(groups):
    return [
        tuple(next(i for i, v in enumerate(g) if v >> t & 1) for t in range(8))
        for g, n in groups.items()
        for _ in range(min(n, 4))
    ]


def projections():
    # 0 versus 1 in the first chart. 3 versus 4 in the second.
    T = [(1, 0, 2, 2), (2, 2, 1, 0)]
    U = [(0, 0, 1, 1), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]

    def test(Q):
        return bool(policy([r + r for r in Q] * 4, 85, 4))

    need = [test(U + t) for t in [T[:1], T[1:], T]]
    assert need == [False, False, True]
    # Two negatives per chart. Duplicate the first negative in each chart.
    V = [(0, 0, 0, 1, 1, 1)]
    for i in [0, 1, 2, 4, 5]:
        V.append(tuple(int(i == j) if i // 3 == j // 3 else 2 for j in range(6)))

    def six(rows):
        return bool(policy([r + (r[1], r[4]) for r in rows] * 4, 9, 4))

    clean = [six(V), six(V + [(2, 2, 2, 1, 0, 0)])]
    assert clean == [False, True]
    return [need, clean]


def capacity(A, required):
    # Strengthen every unilateral split by giving the other chart its own answer.
    T = Counter({(71, 184): 4})
    cross = {1 << required}
    for a in A:
        both = []
        for side in [LEFT, RIGHT]:
            X = {a[t] for t in side}
            assert len(X) <= 2
            if len(X) == 2:
                both.append(X)
                g = blocks([a[t] if t in side else -1 for t in range(8)])
                if g == (1, 70, 184) and a[0] % 429 == required:
                    assert X == {required, required + 429}
                    continue
                T[g] += 1
        if len(both) == 2:
            assert both[0].isdisjoint(both[1])
            cross.update(tokenpair(x, y) for x, y in product(*both))
    assert policy(trials(T), 9, 4) is None
    return cross, sorted(T.items())


def ternary(A, i, j, k, l):
    # On opposite pairs (i,j),(k,l), some read needs three answers
    # with an actual split of i,j, even with unlimited reuse.
    out = set()
    for a in A:
        if a[i] == a[j]:
            continue
        assert a[k] == a[l]
        r = {a[i], a[j], a[k]}
        if len(r) == 3:
            out.update(tokenpair(x, y) for x, y in combinations(r, 2))
    return out


def obligations(X):
    D = []
    for j in (1, 3, 4):
        A = X[j]
        for x, y in ((0, 1), (0, 2), (3, 4), (3, 5)):
            k = 3 - x
            D.append(ternary(A, x, y, k, k + 1))
        assert all(
            len({a[t] for t in s}) <= 2 for a in A for s in [(0, 1, 2), (3, 4, 5)]
        )
        assert all(a[0] == a[1] == a[2] or a[3] == a[4] == a[5] for a in A)
    D.append(ternary(X[3], 3, 7, 0, 1))
    T = []
    for j, r in [(1, 92), (4, 108)]:
        clause, t = capacity(X[j], r)
        D.append(clause)
        T.append(t)
    return D, T


def primaries(X):
    def sites(j, r, s):
        return Counter(
            x for a in X[j] if a[r] != a[s] for x in {a[r] % 429, a[s] % 429}
        )

    assert sites(0, 1, 0) == {106: 3, 92: 2}
    assert sites(2, 3, 5) == {285: 5}
    assert all(
        (a[i] - a[k]) % 429 == 0 for j, i, k in [(0, 1, 0), (2, 3, 5)] for a in X[j]
    )
    H = sites(0, 3, 5)
    assert len(H) == 6 and set(H.values()) == {1}
    G = [(1, {106}), (1, {285}), (3, set(H))]
    for j, i, k, m in [(4, 0, 2, 106), (6, 3, 5, 322), (2, 3, 7, 285)]:
        V = sites(j, i, k)
        assert V.pop(m) < 3
        G.append((1, set(V)))
    for j, m in [(1, 115), (4, 322)]:
        assert {a[3] % 429 for a in X[j] if a[3] != a[4] == a[5]} == {m}
        assert all(a[3] % 429 == a[4] % 429 for a in X[j] if a[3] != a[4] == a[5])
        G.append((1, {m}))
    assert sum(len(s) for n, s in G) == len(set.union(*(s for n, s in G)))
    return sorted([n, sorted(s)] for n, s in G)


def complete(groups, D):
    # Initially credit every possible primary at once. A dual token costs
    # one more, even from this gift. The two forced binary splits forbid doubles.
    base = mask(x for n, s in groups for x in s)
    outside = []
    for S in D:
        H = {r & ~base for r in S if not r & mask((535, 714))}
        if 0 not in H:
            outside.append(
                sorted(r for r in H if not any(j != r and j & r == j for j in H))
            )
    outside.sort(key=lambda t: (len(t), t))

    def fill(a):
        for row in outside:
            if any(r & a == r for r in row):
                continue
            for r in row:
                if (a | r).bit_count() <= 4:
                    yield from fill(a | r)
            return
        yield a

    E = sorted(set(fill(0)))
    assert E and all(t.bit_count() == 4 for t in E)
    # Therefore every remaining installation with <=14 labels buys exactly
    # the ten primary tokens and four outside tokens. Restore exclusivity.
    masks = [
        sum(row)
        for row in product(*([mask(q) for q in combinations(s, n)] for n, s in groups))
    ]
    has = {v: mask(i for i, m in enumerate(masks) if m >> v & 1) for v in digits(base)}

    def compatible(t):
        R = (1 << len(masks)) - 1
        for v in digits(base & t):
            R &= has[v]
        return R

    failed = Counter()
    for t in E:
        assert not (t >> 429) & ~(base | t)
        ok = compatible(t >> 429)
        for k, S in enumerate(D):
            W = 0
            for r in S:
                if not r & ~(base | t):
                    W |= compatible(r)
            ok &= W
            if not ok:
                failed[k] += 1
                break
        assert not ok
    return {
        "outside": [len(x) for x in outside],
        "primary_choices": len(masks),
        "extra": [list(digits(t)) for t in E],
        "first_rejection": sorted(failed.items()),
    }


def lower(X):
    tasks, T = obligations(X)
    groups = primaries(X)
    return dict(
        projections=projections(),
        capacity=T,
        groups=groups,
        clauses=list(map(len, tasks)),
        **complete(groups, tasks),
    )


def upper(banks):
    chart = []
    code = dict.fromkeys(ONE, 1) | dict.fromkeys(TWO, 2)
    assert len(code) == 15
    for h, q, d, S, ids, A in banks:
        proofs = []
        for k in range(2, 4 if d == 4 else 3):
            M = [tuple(min(k - 1, code.get(x % 858, 0)) for x in a) for a in A]
            T = policy(M, S, 7 - k)
            assert T
            logs = verify(M, S, k, T)
            P = [[j, ids[j], A[j], M[j]] for j in sorted({r[-1] for r in T})]
            assert max(x for x, n in logs) == 7 - k
            proofs.append([k, T, P, logs])
        chart.append([h, q, S, proofs])
    return chart


def run():
    data = list(banks())
    assert [(h, q) for h, q, *_ in data] == list(
        product((2713, 2809, 10041, 10073), range(2))
    )
    X = [[tuple(x % 858 for x in a) for a in B] for *_, B in data]
    return {"codes": [ONE, TWO], "lower": lower(X), "upper": upper(data)}


if __name__ == "__main__":
    emit(run)
