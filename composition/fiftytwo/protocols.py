"""Static binary prefix codes optimized jointly with the full adaptive reader."""

from functools import cache
from itertools import permutations

from ..fortyeight.recovery import compatibility, r
from .common import old
from .digits import trees


def codes(n):
    return sorted({q for shape in trees(n) for q in permutations(shape)})


def panel(h, P, stop, common, depth=5):
    allowed = compatibility(h)

    def terminal(s):
        if not common:
            return all(t[s] for t in allowed)
        return all(r.bill(s, d)[0][0] <= (60 if s & h else 72) for d in (0, 1))

    start = (h | 32, 0, depth)

    @cache
    def count(s):
        x, y, n = s
        return (2 * n + 1) * x.bit_count() + y.bit_count()

    @cache
    def children(s, p):
        x, y, n = s
        nodes = tuple((x & m, (y & m) | (x & ~m), n - 1) for m in (63 ^ p, p, 0))
        assert sum(map(count, nodes)) == count(s)
        return nodes

    best = None
    for A in codes(len(P) + int(stop)):
        for B in codes(3):

            @cache
            def price(s, A=A, B=B):
                if not count(s):
                    return 0
                x, y, n = s
                win = 10000
                if terminal(x | y):
                    if not n:
                        return 0
                    if stop:
                        win = A[-1]
                if n:
                    for j, p in enumerate(P):
                        win = min(
                            win,
                            A[j]
                            + max(
                                k + price(u)
                                for u, k in zip(children(s, p), B)
                                if count(u)
                            ),
                        )
                return win

            limit = price(start)
            if limit >= 10000 or best and limit > best[0]:
                continue

            @cache
            def total(s, cap, A=A, B=B, price=price):
                if not count(s):
                    return 0, ()
                x, y, n = s
                if not n:
                    assert terminal(x | y)
                    return 0, ()
                options = []
                if stop and terminal(x | y) and cap >= A[-1]:
                    options.append((count(s) * A[-1], ()))
                for j, p in enumerate(P):
                    U = children(s, p)
                    if any(
                        count(v) and price(v) + A[j] + k > cap for v, k in zip(U, B)
                    ):
                        continue
                    nxt = [total(v, cap - A[j] - k) for v, k in zip(U, B)]
                    bill = count(s) * A[j] + sum(
                        t[0] + k * count(v) for t, k, v in zip(nxt, B, U)
                    )
                    options.append((bill, (p, tuple(t[1] for t in nxt))))
                return min(options)

            cost, tree = total(start, limit)
            trial = (limit, cost, A, B, tree)
            if best is None or trial < best:
                best = trial
    if best is None:
        return
    worst, bill, A, B, tree = best
    # Replay every clean, flipped and invalid script, including faults
    # scheduled after the final stop.
    fees = []
    reached = {}
    for i in range(6):
        if not start[0] >> i & 1:
            continue
        for e in range(2 * depth + 1):
            v = tree
            paid = 0
            key = []
            for j in range(depth):
                if not v:
                    assert stop
                    paid += A[-1]
                    break
                p, U = v
                b = (p >> i) & 1
                if e == 2 * j:
                    b = 1 - b
                elif e == 2 * j + 1:
                    b = 2
                paid += A[P.index(p)] + B[b]
                key.append(b)
                v = U[b]
            fees.append(paid)
            reached[tuple(key)] = reached.get(tuple(key), 0) | 1 << i
    assert (max(fees), sum(fees)) == (worst, bill)
    assert all(terminal(s) for s in reached.values())
    return best


def run(times, inputs):
    log = []
    for h, P, *_ in old("protocols"):
        cases = [
            [common, stop, panel(h, P, stop, common)]
            for common in (False, True)
            for stop in (False, True)
        ]
        extra = None
        if len(P) == 3:
            assert panel(h, P, False, True, 6) is None
            extra = [panel(h, P, stop, True, 7) for stop in (False, True)]
            assert all(extra)
        log.append([h, P, cases, extra])
    return log
