"""Two delayed branches, a second public slope order and a severed tap."""

from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import prod

from ..fiftyfour._branchorder import assignments, norm, project, shapes, slots
from ..liv_pilot.branches import orthogonal, reduce_rows


def complete(omissions, a):
    # All projective quadratics. In every surviving triple no two
    # row vectors may coincide and the third must miss their line.
    points, all_, zeros, step = project(7)
    by = []
    for group in omissions:
        f = all_
        for v in group:
            f &= zeros[a[v]]
        by.append(f)
    stack = []

    def visit(live):
        if len(stack) == len(by):
            return [points[i] for i in stack]
        z = live & by[len(stack)]
        while z:
            b = z & -z
            z -= b
            i = b.bit_length() - 1
            rest = live ^ b
            for k in stack:
                rest &= step[i][k]
            stack.append(i)
            answer = visit(rest)
            stack.pop()
            if answer is not None:
                return answer
        return None

    return visit(all_)


def check(a, omissions):
    p = complete(omissions, a)
    assert p
    weights = [pow(prod(x - y for y in a if x != y), -1, 7) for x in a]
    rows = []
    for (u, v, w), H in zip(p, omissions, strict=True):
        row = [y * (u + v * x + w * x * x) % 7 for x, y in zip(a, weights, strict=True)]
        assert all(not row[j] for j in H)
        assert all(
            sum(x**k * y for x, y in zip(a, row, strict=True)) % 7 == 0
            for k in range(4)
        )
        rows.append(row)
    assert all(len(reduce_rows(A, 7)) == 3 for A in combinations(rows, 3))
    return rows


def reachable(n):
    # Fix the first assignment to identity. Normalize the other by affine maps.
    identity = tuple(range(7))
    A = assignments(7)
    static = {}
    online = {}
    for cost in range(5 * n, 5 * n + 5):
        for shape in shapes(7):
            E, O, _ = slots(shape)
            if 7 * n - 2 * len(E) - len(O) != cost or len(E) + len(O) > n:
                continue
            H = E + [(i,) for i in O] + [()] * (n - len(E) - len(O))
            possible = [a for a in A if complete(H, a)]
            for a in possible:
                for v in range(1, 7):
                    for w in range(7):
                        label = tuple((v * t + w) % 7 for t in a)
                        G = [tuple(label[i] for i in g) for g in H]
                        retained = sum(len(g) == 2 and 6 in g for g in G)
                        for b in possible:
                            second = norm(tuple(b[label.index(i)] for i in range(7)))
                            static.setdefault(second, cost)
                            if retained == 2:
                                online.setdefault(second, (cost, G))
                if len(online) == 120:
                    break
            if len(online) == 120:
                break
        if len(online) == 120:
            break
    assert len(static) == len(online) == 120
    assert all(online[b][0] == cost for b, cost in static.items())
    target = norm((1, 0, 2, 3, 4, 5, 6))
    schedule = []
    for b in A:
        cost, G = online[b]
        u, v = check(identity, G), check(b, G)
        assert cost == sum(7 - len(g) for g in G)
        # Each retained minimum row is also a row on the six-label prefix.
        assert (
            len({tuple(x for x in g if x != 6) for g in G if 6 in g and len(g) == 2})
            == 2
        )
        if b in (target, identity):
            schedule.append([b, cost, G, u, v])
    return {
        "readers": n,
        "static_and_online": sorted(Counter(static.values()).items()),
        "orders": schedule,
        "any_pair": [static[b] for b in A],
    }


def hidden(a, old):
    # True top-order ambiguity on this prefix for a zero-padded change.
    return [
        [x**k * prod(x - y for y in a[old:]) % 7 for x in a[:old]]
        for k in range(old - 3)
    ]


def protect(kernel, width):
    # Every old output is a quotient reading. A failed connection may
    # invalidate a whole row. Build the minimum single-fault recovery.
    if len(kernel) == 2:
        assert width == 5
        anchors = 1
        rows = []
        for i in range(4):
            support = [0, i + anchors, (i + 1) % 4 + anchors]
            (t,) = orthogonal([[a[j] for j in support] for a in kernel], 7, 3)
            row = [0] * width
            for j, x in zip(support, t, strict=True):
                row[j] = x
            rows.append(row)
    elif len(kernel) == 1:
        v = kernel[0]
        live = [i for i, q in enumerate(v) if q]
        assert len(live) >= width - 1
        rows = []
        for i, j in zip(live, live[1:] + live[:1], strict=True):
            r = [0] * width
            r[i], r[j] = v[j], -v[i] % 7
            rows.append(r)
        if len(live) < width:
            j = next(k for k in range(width) if not v[k])
            rows[0][j] = 1
            rows.append([int(k == j) for k in range(width)])
    else:
        rows = [[int(k == j) for k in range(width)] for j in range(width)] + [
            [1] * width
        ]
    target = reduce_rows(orthogonal(kernel, 7, width), 7)
    assert len(rows) == len(target) + 1
    assert all(
        reduce_rows(rows[:i] + rows[i + 1 :], 7) == target for i in range(len(rows))
    )
    return sum(bool(x) for t in rows for x in t)


def memory():
    orders = assignments(7)
    stats = []
    for b in orders:
        dims = []
        for n in (5, 6):
            sub = [hidden(a, n) for a in (orders[0], b)]
            combined = reduce_rows([v for K in sub for v in orthogonal(K, 7, n)], 7)
            K = list(orthogonal(combined, 7, n))
            assert all(len(reduce_rows(P + K, 7)) == len(P) for P in sub)
            if n == 5:
                taps = protect(K, n)
                previous = K
            else:
                assert len(reduce_rows(K + [z + [0] for z in previous], 7)) == len(K)
            dims.append(n - len(K))
        stats.append((*dims, taps))
    return {
        "hist": sorted([*k, v] for k, v in Counter(stats).items()),
        "any_pair": stats,
    }


def forest():
    # Reliable pair tests of LIV now suffer one known erasure. Across
    # all possible centres, the outside witnesses are sharp on the star.
    result = []
    for case in (1, 2, 6):
        E = list(combinations(range(6), 2))
        atoms = []
        for k in range(case):
            f = [v for v in range(6) if v != k]
            for i, j in combinations(f, 2):
                atoms.append(
                    {
                        t
                        for t, g in enumerate(E)
                        if k not in g and ((i in g) != (j in g))
                    }
                )
        cuts = [sum(1 << j for j, s in enumerate(atoms) if i in s) for i in range(15)]
        full = (1 << len(atoms)) - 1
        for n in range(4, 11):
            winners = []
            for p in combinations_with_replacement(range(len(E)), n):
                seen = twice = 0
                for i in p:
                    twice |= seen & cuts[i]
                    seen |= cuts[i]
                if twice == full:
                    winners.append(p)
            if winners:
                result.append([case, n, len(winners), [E[j] for j in winners[0]]])
                break
    assert len(result) == 3
    return result


def run(times, inputs):
    return {
        "old_only": memory(),
        "menus": [reachable(7), reachable(8)],
        "forest": forest(),
    }
