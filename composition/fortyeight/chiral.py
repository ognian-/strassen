"""Exact lattice comparison of adaptive price functions on the surcharge square."""

from functools import cache
from itertools import product


def solve(
    orders=(1, 2), surcharge=4, delta=0, reply=None, *, inspect=None, unbounded=False
):
    # Leaves (base, paired, row, column). Positive nodes are maxima,
    # negative nodes minima. Child identifiers intern common subexpressions.
    pool = []

    @cache
    def node(op, t):
        pool.append((op, t))
        return len(pool) - 1

    @cache
    def leq(i, j):
        if i == j:
            return True
        a, A = pool[i]
        b, B = pool[j]
        if a == 1:
            return all(leq(x, j) for x in A)
        if b == -1:
            return all(leq(i, x) for x in B)
        if a or b:
            return (a == -1 and any(leq(x, j) for x in A)) or (
                b == 1 and any(leq(i, x) for x in B)
            )
        if unbounded:
            return all(x <= y for x, y in zip(A, B))
        return (
            A[1] <= B[1]
            and A[0] + 17 * sum(max(0, x - y) for x, y in zip(A[2:], B[2:])) <= B[0]
        )

    def join(op, L):
        raw = sorted({x for i in L for x in (pool[i][1] if pool[i][0] == op else [i])})

        def better(i, j):
            return leq(i, j) if op == -1 else leq(j, i)

        out = []
        for i in raw:
            if any(better(j, i) for j in out):
                continue
            out = [j for j in out if not better(i, j)] + [i]
        return out[0] if len(out) == 1 else node(op, tuple(out))

    @cache
    def shift(i, D):
        o, A = pool[i]
        if o:
            return node(o, tuple(shift(t, D) for t in A))
        return node(0, tuple(x + y for x, y in zip(A, D)))

    def side(anonymous):
        @cache
        def value(B, f):
            R, C = len(B), len(B[0])
            active = [(i, j) for i in range(R) for j in range(C) if B[i][j] >= 0]
            if len(active) == 1 and (
                not anonymous or active[0][0] < R - 1 and active[0][1] < C - 1
            ):
                return node(0, (0, 0, 0, 0))
            offers = []
            for a, b in ((9, 0), (8, 0), (0, 1)):
                replies = []
                for x, y in sorted(
                    {(i if a != 8 else -1, j if a != 9 else -1) for i, j in active}
                ):
                    # If a response uses a fresh symbol, retain the old
                    # anonymous remainder as a distinct copy after it.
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
                    z = value(H, f)
                    if reply and a == 9 and x == reply[0] and f == 2:
                        z = shift(z, (reply[1], 0, 0, 0))
                    replies.append(z)
                else:
                    if f:
                        charge = (
                            (surcharge if a == 0 else 0, 0, int(a == 9), int(a == 8))
                            if f == 2
                            else (0, 0, 0, 0)
                        )
                        replies.append(shift(value(B, f - 1), charge))
                    offers.append(
                        shift(join(1, replies), (a + delta * int(a == 9), b, 0, 0))
                    )
            return join(-1, offers)

        n = 1 if anonymous else 2
        return [value(((e,) * n,) * n, f) for e, f in product(orders, range(3))]

    A, B = side(False), side(True)
    if inspect:
        return inspect(pool, A, B)
    rows = [[a, b, leq(a, b), leq(b, a)] for a, b in zip(A, B)]
    return {"rows": rows, "nodes": len(pool), "tests": leq.cache_info().currsize}


def run(times, inputs):
    return [[h, solve((2,), delta=h)] for h in (-8, -4, 0, 1, 7, 18)]
