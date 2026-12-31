"""Finite ternary floor repair, reserved endpoints and visit clocks."""

from collections import Counter, deque
from itertools import combinations, permutations, product

from ..fiftynine import quotalift as quota
from ..fiftynine.renewals import read


def staircase():
    out = []
    for q, b, e in product((2, 3, 4, 8), (0, 1, 2), (0, 1)):
        d, _, _, X, Y, P, steps = quota.staircase(q, b, e)
        V = [Y[l] for l in P]
        profiles = []

        def record(X=X, V=V, d=d, profiles=profiles):
            h = Counter(quota.layer(x, y, d) for x, y in zip(X, V, strict=True))
            assert all(h[i] for i in range(d))
            profiles.append([h[i] for i in range(d + 1)])

        record()
        for i, j, _ in steps:
            V[i], V[j] = V[j], V[i]
            record()
            assert profiles[-1][-1] <= b
        assert V == Y and profiles[-1] == [3] * d + [0]
        out.append([d, b, len(steps) - 2 * q, profiles])
    return out


def chain():
    _, d, _, left, right = quota.chain(1)
    pairs = [(0, 1)] + [(3**i, 4 * 3**i) for i in range(d - 1)]
    L, R = ([x for x, t in v for _ in range(t)] for v in (left, right))
    out = []
    for lx, ry in [(None, None), *product(sorted(set(L)), sorted(set(R)))]:
        T = tuple(x for x, _ in pairs)
        U = tuple(y for _, y in pairs)
        l, r = L.copy(), R.copy()
        if lx is not None:
            T = (*T, lx)
            U = (*U, ry)
            l.remove(lx)
            r.remove(ry)
        X = (*T, *l)
        lev = [{y: quota.layer(x, y, d) for y in set(U + tuple(r))} for x in X]

        def profile(y, lev=lev):
            return [row[t] for row, t in zip(lev, y, strict=False)]

        def norm(y, X=X):
            p = list(y)
            for x in set(X):
                I = [i for i, z in enumerate(X) if z == x]
                for i, v in zip(I, sorted(p[j] for j in I), strict=True):
                    p[i] = v
            return tuple(p)

        init = set()
        floor = set(range(d))
        early = []
        # Quotient equal left colours for exploration but retain a labelled start.
        witness = {}
        for A in sorted(set(permutations(U))):
            if set(profile(A)) != floor:
                continue
            early.append(A)
            for B in sorted(set(permutations(r))):
                y = (*A, *B)
                if profile(y).count(d) <= 3:
                    init.add(norm(y))
                    witness.setdefault(norm(y), y)
        queue = deque(sorted(init))
        prev = {q: None for q in queue}
        launches = set()
        goal = None
        while queue:
            y = queue.popleft()
            if Counter(profile(y)) == dict.fromkeys(range(d), 2):
                goal = y
                break
            for i, j in combinations(range(len(y)), 2):
                if X[i] == X[j] or y[i] == y[j]:
                    continue
                z = list(y)
                z[i], z[j] = z[j], z[i]
                S = profile(z)
                if S.count(d) > 1 or not floor <= set(S):
                    continue
                w = norm(z)
                if y in init:
                    launches.add(w)
                if w not in prev:
                    queue.append(w)
                    prev[w] = y
        path = []
        if goal:
            nodes = [goal]
            while prev[nodes[-1]] is not None:
                nodes.append(prev[nodes[-1]])
            y = witness[nodes[-1]]
            path.append([X, y, profile(y)])
            for dest in reversed(nodes[:-1]):
                for i, j in combinations(range(len(y)), 2):
                    z = list(y)
                    z[i], z[j] = z[j], z[i]
                    if norm(z) == dest:
                        path.append([i, j, profile(z)])
                        y = z
                        break
                else:
                    raise AssertionError
        out.append([lx, ry, len(early), len(init), len(launches), path])
    return out


def visits():
    table = read("horizons", 58)["calendar"]
    out = {}
    for k in ("1234/0/0", "1234/0/1"):
        a, b, _ = table[k]
        w = [x + y for x, y in zip(a, b, strict=True)]

        def cost(y, j, w=w):
            return max(
                x + u - v + (i == j)
                for i, (x, u, v) in enumerate(zip(w, (0, *y), (*y, 0), strict=True))
            )

        plans = list(product(*(range(min(t, 2) + 1) for t in w[:-1])))
        cases = []
        for m in range(8):
            groups = {}
            for y in plans:
                groups.setdefault(
                    tuple(t for i, t in enumerate(y) if m >> i & 1), []
                ).append(y)
            sol = []
            for c, G in groups.items():
                policy = [min((cost(y, j), y) for y in G) for j in range(4)]
                sol.append([max(z for z, _ in policy), c, policy])
            cases.append([m, *min(sol)])
        out[k] = [w, cases]
    return out


def helpers():
    # Exhaust the clean detours and triangle reversal with fourth colour.
    cases = Counter()
    for a, b, r, c in permutations(range(4)):
        examples = [
            (
                [(a, r), (r, b), (b, a), t],
                [(2, 3), (0, 2), (0, 1)] if t[0] == r else [(2, 3), (1, 3), (0, 3)],
            )
            for t in ((r, c), (c, r))
        ]
        for pairs, swaps in examples:
            left, Y = map(list, zip(*pairs, strict=True))
            for i, j in swaps:
                Y[i], Y[j] = Y[j], Y[i]
                assert Y[i] != left[i] and Y[j] != left[j]
            assert Y[0] == b
            cases["detour"] += 1
        for x in (a, b):
            left = [a, b, r, x]
            Y = [b, r, a, c]
            for i, j in ((3, 1), (1, 2), (2, 0), (0, 3)):
                Y[i], Y[j] = Y[j], Y[i]
                assert Y[i] != left[i] and Y[j] != left[j]
            assert Y == [r, a, b, c]
            cases["triangle"] += 1
    return dict(cases)


def run():
    return {
        "staircase": staircase(),
        "chain": chain(),
        "visits": visits(),
        "detours": helpers(),
        "reserved": [reserved(a) for a in range(1, 7)],
    }


def reserved(a):
    n = 2 * a + 2
    d = n + 1
    x = lambda i: 3 ** (i - 1)
    u = lambda i: 1 + 3**i
    L = 4 + 3**n
    # Reserve one of each late colour. No externally invented endpoint.
    early = [(0, 1), *((x(i), 4 * x(i)) for i in range(1, n + 1))] * (a - 1)
    early += [(0, 4 * x(n)), (1, 4 * x(2)), (x(2), 0), (x(3), 1), (L, 4)]
    early.extend((x(i), 4 * x(i - 1)) for i in range(4, n + 1))
    T = [u(i) for i in range(1, n + 1) for _ in range(a - 1)]
    late = (
        [(0, 0)] * 2
        + [(0, 1)] * (2 * a - 1)
        + [(0, t) for t in T + [u(n)] * a]
        + [(1, 0)] * len(T)
        + [(L, 0)] * (a - 1)
    )
    _, _, _, left, right = quota.chain(a)
    for k, H in enumerate((left, right)):
        assert Counter(z[k] for z in late) + Counter([(L, 0)[k]]) == Counter(dict(H))
    T.extend([u(n)] * (a - 1))
    p = early.copy()

    def state():
        return Counter(quota.layer(y, z, d) for y, z in p)

    assert min(state()[i] for i in range(d)) >= a
    p.extend(late)
    moves = []

    def use(e, f):
        i = p.index(e)
        j = p.index(f)
        p[i] = (e[0], f[1])
        p[j] = (f[0], e[1])
        now = state()
        assert min(now[i] for i in range(d)) >= a and now[d] <= 1
        moves.append([i, j])

    def block():
        use((1, 0), (0, T.pop()))

    use((x(3), 1), (0, 0))
    for i in range(4, n + 1):
        if i > 4:
            block()
        use((x(i), 4 * x(i - 1)), (0, 0))
    use((1, 4 * x(2)), (0, u(n)))
    for _ in range(a - 1):
        use((1, 4), (L, 0))
        for i in reversed(range(2, n + 1)):
            block()
            use((x(i), 4 * x(i)), (0, 0))
    assert not T and state() == dict.fromkeys(range(d), 3 * a - 1)
    return {"a": a, "early": early, "late": late, "moves": moves}
