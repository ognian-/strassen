"""The observation date, the order being visited and the cost of access."""

from collections import Counter, deque
from itertools import accumulate, combinations, permutations, product
from math import prod
from time import perf_counter

from ..fiftyfive.peripheral import canonical, motion, realize

VERTICES = (2, 3, 5, 7, 11)
P = prod(VERTICES)
ORDERS = list(permutations(range(4)))
ID = ORDERS[0]
PAIRS = list(combinations(range(24), 2))


def populations():
    out = []
    for xs in product(*(range(1, p) for p in VERTICES)):
        points = [x * (P // p) for x, p in zip(xs, VERTICES)]
        steps = [(x - y) % P for x, y in zip(points, points[1:] + points[:1])]
        assert sum(steps) % P == 0
        out.append(steps)
    return out


def evaluate(records, order, mark):
    hist = Counter()
    for x in records:
        if mark and 2 * x[0] > P:
            continue
        path = [x[0]] + [x[i + 1] for i in order]
        row = tuple(s // P for s in accumulate(path))
        hist[row] += 1
    return hist


def response(H, j):
    if j == 0:
        return tuple(sorted(H.items()))
    marginal = Counter()
    for row, w in H.items():
        marginal[row[j - 1]] += w
    return tuple(sorted(marginal.items()))


def menus(tables, dates):
    M = {}
    for j in dates:
        rows = [response(h, j) for h in tables]
        for p in ORDERS:
            perm = [ORDERS.index(tuple(w[i] for i in p)) for w in ORDERS]
            key = sum(
                1 << k
                for k, (a, b) in enumerate(PAIRS)
                if rows[perm[a]] != rows[perm[b]]
            )
            M[p, j] = key
    return M


def sizes(m):
    parent = list(range(24))
    for k, (a, b) in enumerate(PAIRS):
        if not (m >> k & 1):
            parent[b] = parent[a]
    return sorted(Counter(parent).values(), reverse=True)


def moves(p):
    for j in range(3):
        q = list(p)
        q[j], q[j + 1] = q[j + 1], q[j]
        yield j, tuple(q)


def price(menus, dates):
    M = {k: v for k, v in menus.items() if k[1] in dates}
    target = 0
    for v in M.values():
        target |= v
    costs = {0: []}
    tests = {v: k for k, v in M.items()}
    todo = deque([0])
    while todo:
        mask = todo.popleft()
        if mask == target:
            break
        for v, k in tests.items():
            if mask | v not in costs:
                costs[mask | v] = costs[mask] + [k]
                todo.append(mask | v)
    static = costs[target]
    initial = (ID, 0)
    seen = {initial: []}
    queue = deque([initial])
    leave = None
    while queue:
        p, m = queue.popleft()
        path = seen[p, m]
        if m == target:
            if leave is None:
                leave = path
            if p == ID:
                break
        actions = [(i + 1, (q, m)) for i, q in moves(p)]
        actions.extend((-(j or 6), (p, m | M[p, j])) for j in dates)
        for act, state in actions:
            if state not in seen:
                seen[state] = path + [act]
                queue.append(state)
    now = 0
    for j in dates:
        now |= M[ID, j]
    closed = seen[ID, target]
    for path in (leave, closed):
        p = ID
        got = 0
        for x in path:
            if x > 0:
                p = dict(moves(p))[x - 1]
            else:
                got |= M[p, -x if x != -6 else 0]
        assert got == target
    assert p == ID
    return {
        "start": sizes(now),
        "full": sizes(target),
        "static": static,
        "open": leave,
        "closed": closed,
        "count": len(seen),
    }


def braid(word):
    outer = tuple(range(1, 5))
    g = [x for x in word if x > 0]
    assert g == [1, 2, 1] * 2
    actions = []
    for s in (g, [-x for x in g], g[:3] + [-x for x in g[3:]]):
        t = tuple(motion(w, s) for w in canonical(4))
        assert motion(outer, s) == outer and realize(t) is not None
        actions.append(t)
    endpoints = [tuple(w[len(w) // 2] for w in t) for t in actions]
    assert len(set(endpoints)) == 1 and actions[0] != actions[-1] == canonical(4)
    assert actions[0] == tuple(motion(w, [1, 2] * 3) for w in canonical(4))
    return [g, endpoints[0], actions]


def run(times, inputs):
    started = perf_counter()
    A = populations()
    results = {}
    for mark in (0, 1):
        H = [evaluate(A, w, mark) for w in ORDERS]
        M = menus(H, [2, 3, 4, 5, 0])
        data = {
            j: price(M, D)
            for j, D in [("dates", [2, 3, 4, 5]), ("joint", [0]), ("first", [2])]
        }
        for r in data.values():
            r["installation"] = mark
        results[str(mark)] = data
        if mark:
            compare = []
            for w in ((1, 0, 2, 3), (2, 0, 1, 3)):
                h = H[ORDERS.index(w)]
                compare.append([response(h, j) for j in (2, 3, 4, 5, 0)])
    prices = results["1"]["dates"]
    times["search"] = perf_counter() - started
    return {
        "prices": results,
        "known_tie": compare,
        "braid": braid(prices["closed"]),
        "doubling": doubling(A),
    }


def doubling(rows):
    # On a single labelled loop expose the original and the doubled carries.
    # Charge for the leading bits of selected intermediate phases.
    def key(steps):
        b = r = u = 0
        K = []
        J = []
        B = []
        digits = []
        for x in steps:
            k, r = divmod(r + x, P)
            j, u = divmod(u + 2 * x % P, P)
            d = 2 * x // P
            assert 2 * k == b + d + j - 2 * r // P
            b = 2 * r // P
            assert d == ((b - j - (B[-1] if B else 0)) % 2)
            K.append(k)
            J.append(j)
            B.append(b)
            digits.append(d)
        assert not b and u == r == 0
        return tuple(K), tuple(J), tuple(B[:-1]), tuple(digits)

    # Real positive shortcut representatives, all five-bit words.
    table = {}
    for x in range(1, 33):
        n = x
        word = []
        for i in range(5):
            word.append(n % 2)
            n = (3 * n + 1) // 2 if n % 2 else n // 2
        a = 1
        z = 0
        for d in reversed(word):
            z = 2 * z + a * d
            a *= 3**d
        assert 32 * n == a * x + z
        table[tuple(word)] = (x, n)
    assert len(table) == 32
    records = [key([x[0]] + [x[i + 1] for i in w]) for x in rows for w in ORDERS]
    results = []
    for keep in [False, True]:
        costs = []
        for mask in range(16):
            seen = {}
            worst = 0
            for K, J, B, d in records:
                view = (
                    K if keep else (),
                    J,
                    tuple(b for i, b in enumerate(B) if mask >> i & 1),
                )
                u = seen.setdefault(view, set())
                u.add(table[d])
                worst = max(worst, len(u))
            costs.append([mask, worst, len(seen)])
        results.append(costs)
    return {"bits": results, "shortcut_pairs": sorted({table[d] for *_, d in records})}
