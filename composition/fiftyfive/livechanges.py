"""One-redirect migrations with diagnostic coverage at every legal intermediate step."""

from collections import Counter, defaultdict, deque
from functools import cache
from itertools import combinations, pairwise, product

from ..fiftyfour._armbook import Repairs, sources
from ..fiftyfour._dispatch import ARMS, QUOTA
from ..fortyseven.common import past


def arrangements(p):
    for t in ARMS:
        positions = [[a for a in p.parts if a[0] == j] for j in ARMS]
        for row in product(
            *(combinations(R, v - (a == t)) for R, v, a in zip(positions, QUOTA, ARMS))
        ):
            yield frozenset(x for U in row for x in U)


def dormant(p):
    costs = {}
    for K in arrangements(p):
        acts = [(S, v) for Q, S, v in p.terms if Q <= K]
        n = p.base - sum(v for S, v in acts)
        if n > 1025:
            continue
        loss = Counter()
        for S, v in acts:
            for x in S:
                loss[x] += v
        costs[K] = (n, loss)
    return costs


def prices(costs, B, prefix):
    return {
        K: frozenset(
            v for v, g in loss.items() if n + g > B and (not prefix or v[1] < 246)
        )
        for K, (n, loss) in costs.items()
        if n <= B
    }


def walls(K):
    return sorted([K - {x} for x in K], key=sorted)


def lines(P):
    parts = defaultdict(list)
    for K in P:
        for x in K:
            parts[K - {x}].append(K)

    def neighbors(K):
        for x in K:
            for L in parts[K - {x}]:
                if K == L:
                    continue
                V = K | L
                if all(sum(u == a for u, _ in V) <= q for a, q in zip(ARMS, QUOTA)):
                    yield L

    return neighbors


def bestcost(P, X, Y, fixed):
    lower = []
    choices = []
    H = lambda a, b: len(P[a] | P[b]) if fixed else max(len(P[a]), len(P[b]))
    for a, b in product(walls(X), walls(Y)):
        if a not in P or b not in P:
            continue
        lower.append(H(a, b))
        if a == b or (
            len(a | b) == 4
            and all(sum(u == j for u, _ in a | b) <= q for j, q in zip(ARMS, QUOTA))
        ):
            choices.append((H(a, b), [a] if a == b else [a, b]))
    if not lower:
        return None
    low = min(lower)
    high, path = min(choices, key=lambda w: (w[0], len(w[1])))
    if low == high:
        return low, high, path, 0
    N = lines(P)
    active = defaultdict(list)
    Q = deque()

    def send(u, f, s):
        v = P[u] | f if fixed else max(f, len(P[u]))
        size = len(v) if fixed else v
        if size >= high or any(x <= v for x in active[u]):
            return
        active[u] = [v] + [x for x in active[u] if not v <= x]
        Q.append((u, v, s + [u]))

    for u in walls(X):
        if u in P:
            send(u, frozenset() if fixed else 0, [])
    states = 0
    while Q:
        u, v, s = Q.popleft()
        states += 1
        if v not in active[u]:
            continue
        if u <= Y:
            z = len(v) if fixed else v
            if z < high:
                high, path = z, s
            if high == low:
                break
            continue
        for t in N(u):
            send(t, v, s)
    return low, high, path, states


B = frozenset(((4, 243), (4, 319), (16, 319), (64, 245)))
corners = [
    B,
    B - {(16, 319)} | {(16, 343)},
    B - {(64, 245)} | {(64, 346)},
    B - {(16, 319), (64, 245)} | {(16, 343), (64, 346)},
]


def changes(p):
    @cache
    def inspect(K, Y):
        assert p.support(Y) <= K
        return p.cost(Y), {e: p.cost(Y - {e}) for e in sorted(Y)}

    def trace(X, Z, way):
        seq = [X] + [a | b for a, b in pairwise(way)] + [Z]
        Y = p.active(X)
        yield X, Y
        for a, b, W in zip(seq, seq[1:], way):
            assert W <= a and W <= b and len(a) == len(b) == 4
            if a == b:
                continue
            for e in sorted(p.active(a) - p.active(W)):
                Y = Y - {e}
                yield a, Y
            assert Y == p.active(W)
            yield b, Y
            for e in sorted(p.active(b) - p.active(W)):
                Y = Y | {e}
                yield b, Y
            assert Y == p.active(b)

    def verify(X, Z, way, v, cap, prefix, fixed):
        seen = set()
        peak = 0
        watch = 0
        for j, (K, Y) in enumerate(trace(X, Z, way)):
            n, L = inspect(K, Y)
            peak = max(peak, n)
            assert peak <= cap
            D = {e for e, fee in L.items() if fee > cap and (not prefix or e[1] < 246)}
            seen |= D
            watch = max(watch, len(D))
        assert v == (len(seen) if fixed else watch)
        return [peak, j, len(seen), watch]

    return inspect, verify


def initial(r, inspect):
    p = r.p
    result = []
    for i, I in enumerate(sources()):
        force, w, Y, _ = r.source(I)
        K, R = r.target(force, w, Y, 0)
        assert K == r.splits(243, w)
        terms = [S for Q, S, v in p.terms if Q <= K]
        required = frozenset.union(*terms)
        n, W = inspect(K, R)
        D, K0 = 1010 + (w == 199), K
        assert p.audit(K, R) == n
        costs = []
        for prefix in (True, False):
            changes = sorted(e for e in required - R if not prefix or e[1] < 246)
            z = R
            for e in sorted(required - R, key=lambda e: (e in changes, e)):
                a, old = inspect(K, z)
                z = z | {e}
                b, new = inspect(K, z)
                assert (
                    a >= b and all(new[x] <= y for x, y in old.items()) and new[e] == a
                )
            assert p.audit(K0, z) == D
            costs.append(len(changes))
        prices = []
        for b in range(n, max(W.values()) + 1):
            q = [x for x, v in W.items() if v > b]
            prices.append([b, len(q), sum(x[1] < 246 for x in q)])
        result.append([i, w, n, D, costs, prices])
    return result


def run(times, inputs):
    r = Repairs()
    p = r.p
    inspect, verify = changes(p)
    early = initial(r, inspect)
    Z = dormant(p)
    assert min(n for n, v in Z.values()) == 1016
    logs = []
    steps = set()
    for prefix in (False, True):
        for cap in range(1016, 1026):
            P = prices(Z, cap, prefix)
            for i, j in combinations(range(4), 2):
                X, Y = corners[i], corners[j]
                row = []
                for fixed in (False, True):
                    hit = bestcost(P, X, Y, fixed)
                    if hit:
                        low, v, path, states = hit
                        u = verify(X, Y, path, v, cap, prefix, fixed)
                        row.append([low, v, states, [sorted(w) for w in path], u])
                        seq = [X] + [a | b for a, b in pairwise(path)] + [Y]
                        for w, k, l in zip(path, seq, seq[1:]):
                            if k != l:
                                steps.add((w, k))
                                steps.add((w, l))
                    else:
                        assert j == 3 and cap == 1016
                logs.append([int(prefix), cap, len(P), i, j, row])
    for K in corners:
        p.audit(K, p.active(K))
    for w, K in sorted(steps, key=lambda z: (sorted(z[0]), sorted(z[1]))):
        p.audit(K, p.active(w))
    # Recheck the two alternative switches and return of the historical setting.
    control = []
    for n, d, z, _, _, _ in past(54, "armlimits")["protected"][:9]:
        winners = []
        for i, k in enumerate(corners):
            a, c = inspect(k, p.active(k))
            if a <= n and sum(v > n for v in c.values()) == d:
                winners.append(i)
        assert winners
        control.append([n, d, winners])
    return {
        "presets": early,
        "checks": p.audit.cache_info().currsize,
        "settings": inspect.cache_info().currsize,
        "nodes": len(Z),
        "corners": [sorted(k) for k in corners],
        "calibration": control,
        "routes": logs,
    }
