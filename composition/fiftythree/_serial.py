"""Two consecutive paired-response games with a common erasure balance."""

from functools import cache


@cache
def graph(order, anonymous):
    n = 1 if anonymous else 2
    pool = []

    @cache
    def add(key):
        pool.append(key)
        return len(pool) - 1

    @cache
    def step(B, f):
        R, C = len(B), len(B[0])
        active = [(i, j) for i in range(R) for j in range(C) if B[i][j] >= 0]
        if len(active) == 1 and (
            not anonymous or active[0][0] < R - 1 and active[0][1] < C - 1
        ):
            return add((f, int(active[0][0] != 0), ()))
        offers = []
        for a in range(3):  # row, column, pair
            replies = []
            for x, y in sorted(
                {(i if a != 1 else -1, j if a != 0 else -1) for i, j in active}
            ):
                U = R + int(anonymous and x == R - 1)
                V = C + int(anonymous and y == C - 1)
                H = tuple(
                    tuple(
                        max(
                            -1,
                            B[min(i, R - 1)][min(j, C - 1)]
                            - int((x >= 0 and x != i) or (y >= 0 and y != j)),
                        )
                        for j in range(V)
                    )
                    for i in range(U)
                )
                if H == B:
                    break
                replies.append((step(H, f), x if f == 2 and a == 0 and x < 2 else -1))
            else:
                if f:
                    replies.append((step(B, f - 1), -2))
                offers.append((a, tuple(sorted(set(replies)))))
        assert offers
        return add((f, -1, tuple(offers)))

    roots = [step(((order,) * n,) * n, f) for f in range(3)]
    assert all(r < len(pool) for r in roots)
    return pool, roots


def prune(offers):
    best = []
    for a, b in sorted(set(offers)):
        if not best or b < best[-1][1]:
            best.append((a, b))
    return best


def shifts(f, a, r, p, d, unit=1):
    fee = (4 * unit if a == 2 else p[1 + a]) if r == -2 and f == 2 else 0
    return (9 * unit, 8 * unit, p[0])[a] + fee, d * (r == 0), d * (r == 1)


def paired(g, p, d, unit=1):
    pool, roots = g
    state = []
    for f, b, actions in pool:
        if b >= 0:
            state.append([(0, 0)])
            continue
        union = []
        for a, replies in actions:
            L = [(0, 0)]
            for j, r in replies:
                c, u, v = shifts(f, a, r, p, d, unit)
                L = prune(
                    (max(s, x + c + u), max(t, y + c + v))
                    for s, t in L
                    for x, y in state[j]
                )
            union += L
        state.append(prune(union))
    return [state[i] for i in roots]


def first(g, p, d, term, mode=0, unit=1):
    pool, roots = g
    V = []
    for f, b, offers in pool:
        if b >= 0:
            V.append(term[f][b])
        else:
            actions = []
            for a, replies in offers:
                high = 0
                for j, r in replies:
                    c, u, v = shifts(f, a, r, p, d, unit)
                    high = max(high, V[j] + c + (u if mode == 0 else v))
                actions.append(high)
            V.append(min(actions))
    return tuple(V[i] for i in roots)


def compose(g1, g2, p, d, mode=0, unit=1):
    Q = paired(g2, p, d, unit)
    assert len(Q[0]) == len(Q[1]) == 1
    terminals = [(min(c for c, b in q), min(b for c, b in q)) for q in Q]
    with_mark = first(g1, p, d, terminals, mode, unit)
    hidden = [first(g1, p, d, [*terminals[:2], x], mode, unit) for x in Q[2]]
    return Q, with_mark, tuple(min(t) for t in zip(*hidden)), hidden
