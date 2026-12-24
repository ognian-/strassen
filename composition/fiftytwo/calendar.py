"""Adjacent optimal flows. The uniform-price rule and its first weighted failure."""

from itertools import combinations, product

from ..fiftyone.calendar import model, old, past, plan, solve


def uniform(slots):
    def end(t, x):
        return next(
            (j for j in range(t + 1, len(slots)) if x not in slots[j][1]), len(slots)
        )

    prev = set()
    out = []
    price = 0
    for i, (n, A) in enumerate(slots):
        prev0 = prev
        prev = set(
            sorted(A, key=lambda x, i=i, prev0=prev0: (x not in prev0, -end(i, x), x))[
                :n
            ]
        )
        price += len(prev - prev0)
        out.append(sum(prev))
    return price, out


def shrink(slots):
    return [(max(n - 1, 0), A) for n, A in slots]


def small(slots, cost):
    def best(layers):
        dp = {(0,) * len(layers): (0, [])}
        for t in range(len(slots)):
            T = [
                [sum(C) for C in combinations(sorted(layer[t][1]), layer[t][0])]
                for layer in layers
            ]
            dp = {
                v: min(
                    (
                        c
                        + sum(
                            cost[p] for x, y in zip(v, q) for p in cost if x & ~y & p
                        ),
                        trail + [v],
                    )
                    for q, (c, trail) in dp.items()
                )
                for v in product(*T)
                if len(v) == 1 or not v[1] & ~v[0]
            }
        return min(dp.values())

    A = best([slots])
    B = best([shrink(slots)])
    J = best([slots, shrink(slots)])
    return A, B, J


def physical(slots, fee):
    a = solve(slots, 1, fee)
    b = solve(shrink(slots), 1, fee)

    def exchange():
        z = [x[:] for x in [a[1][0], b[1][0]]]

        def good(Z):
            return all(not y & ~x for x, y in zip(*Z))

        if good(z):
            return []
        # A two-label swap along one maximal or partial interval.
        for j, q in enumerate(z):
            for i, (_, A) in enumerate(slots):
                for x in sorted(A):
                    if not x & q[i]:
                        continue
                    for y in sorted(A):
                        if y & q[i]:
                            continue
                        N = [h[:] for h in z]
                        for k in range(i, len(slots)):
                            if y not in slots[k][1] or not x & q[k] or y & q[k]:
                                break
                            N[j][k] ^= x | y
                            if not good(N):
                                continue
                            value = sum(
                                fee(t, p)
                                for t, (_, U) in enumerate(slots)
                                for p in U
                                if N[j][t] & p and (not t or not N[j][t - 1] & p)
                            )
                            if value == [a, b][j][0]:
                                return [j, i, k, x, y]

    e = exchange()
    both = solve(slots, 2, fee)
    if e is not None:
        assert a[0] + b[0] == both[0]
    return [a[0] + b[0], both[0], e, *[q[1] for q in (a, b, both)]]


def run(times, inputs):
    # All four-date schedules on three labels with nonempty loads.
    opts = [
        (n, set(G))
        for k in range(1, 4)
        for G in combinations([1, 2, 4], k)
        for n in range(1, k + 1)
    ]
    count = 0
    for slots in product(opts, repeat=4):
        A, B = map(uniform, [slots, shrink(slots)])
        assert all(not y & ~x for x, y in zip(A[1], B[1]))
        a, b, j = small(slots, {1: 1, 2: 1, 4: 1})
        assert A[0] + B[0] == j[0] == a[0] + b[0]
        count += 1
    simple = [(1, {1}), (2, {1, 2, 4}), (1, {2})]
    sample = small(simple, {1: 2, 2: 2, 4: 1})
    assert sample[0][0] + sample[1][0] < sample[2][0]
    from random import Random

    rand = Random(52028)
    cases = []
    for j, d in old("spells")["controls"]:
        p = plan(past(45, "third")["cases"][j][1:])
        for cap in ("12", "13"):
            if cap not in d:
                continue
            ops, m, _, users = model(p, 0)
            slots = []
            for i in [*d[cap][3], 0]:
                V = {b for b, r in users.items() if not b & m and r & (m | 1)}
                slots.append(
                    (max(0, len(V) - int(cap)), {b for b in V if not b & ops.get(i, 0)})
                )
                if i:
                    m ^= 1 << i
            assert not m
            A, B = map(uniform, [slots, shrink(slots)])
            assert all(not y & ~x for x, y in zip(A[1], B[1]))
            control = physical(slots, lambda i, b: 1)
            assert A[0] + B[0] == control[0] == control[1]
            rows = []
            for _ in range(16):
                price = {b: rand.randint(1, 7) for b in sorted(users)}
                z = physical(slots, lambda i, b, price=price: price[b])
                if z[1] > z[0] and not any(x[1] > x[0] for x in rows):
                    cert = [unit_bound(slots, price, v) for v in [False, True]]
                    assert [x[0] for x in cert] == z[:2], [(k, l) for k, l, _ in cert]
                    rows.append([*z, sorted(price.items()), cert])
                else:
                    rows.append(z[:3])
            cases.append([j, cap, control[:3], rows])
    return {"control": count, "weighted": sample, "compiler": cases}


def unit_bound(slots, price, nested, witness=None):
    """Integer Lagrange lower bound. No numerical tolerance in validation."""
    cost = []
    eq = []
    nums = []
    pairs = []
    state = {}
    for l, P in enumerate([slots, shrink(slots)]):
        for i, (n, A) in enumerate(P):
            g = []
            for x in sorted(A):
                k = len(cost)
                g.append(k)
                state[l, i, x] = k
                cost.extend((0, price[x]))
                expr = [(k, 1), (k + 1, -1)]
                if (l, i - 1, x) in state:
                    expr.append((state[l, i - 1, x], -1))
                pairs.append(expr)
                if l and nested:
                    pairs.append([(k, 1), (state[0, i, x], -1)])
            eq.append([(k, 1) for k in g])
            nums.append(n)
    if witness is None:
        from scipy.optimize import linprog
        from scipy.sparse import coo_matrix

        def arr(L):
            v = [(i, j, w) for i, row in enumerate(L) for j, w in row]
            i, j, h = zip(*v)
            return coo_matrix((h, (i, j)), shape=(len(L), len(cost)))

        z = linprog(
            cost,
            A_ub=arr(pairs),
            b_ub=[0] * len(pairs),
            A_eq=arr(eq),
            b_eq=nums,
            bounds=(0, 1),
        )
        assert z.success
        scale = 1000
        witness = [
            scale,
            [
                [i, round(-x * scale)]
                for i, x in enumerate(z.ineqlin.marginals)
                if round(-x * scale)
            ],
            [
                [i, round(-x * scale)]
                for i, x in enumerate(z.eqlin.marginals)
                if round(-x * scale)
            ],
        ]
    scale, penalty, credit = witness
    assert scale > 0 and all(x >= 0 for i, x in penalty)
    V = [x * scale for x in cost]
    shift = 0
    for i, x in penalty:
        for j, h in pairs[i]:
            V[j] += x * h
    for i, x in credit:
        for j, h in eq[i]:
            V[j] += x * h
        shift -= nums[i] * x
    raw = shift + sum(min(z, 0) for z in V)
    return [-(-raw // scale), raw, witness]
