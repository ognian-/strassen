"""Worst and total transcript costs on all five-slot error scripts."""

from functools import cache

from ..fortyeight.recovery import compatibility
from .common import old


def quote(h, P, stop, price):
    ok = compatibility(h)

    @cache
    def solve(x, y, n):
        if not (x | y):
            return 0, 0, ()
        done = all(t[x | y] for t in ok)
        count = x.bit_count() * (2 * n + 1) + y.bit_count()
        if done and (stop or not n):
            return (2 * int(n > 0), 2 * int(n > 0) * count, ())
        if not n:
            return (1000, 0, ())
        z = []
        for p in P:
            children = [solve(x & m, (y & m) | (x & ~m), n - 1) for m in (63 ^ p, p, 0)]
            k = (len(P) + int(stop) - 1).bit_length() + price
            z.append(
                (
                    k + max(u[0] for u in children),
                    k * count + sum(u[1] for u in children),
                    (p, [u[2] for u in children]),
                )
            )
        return min(z)

    a, b, _w = solve(32 | h, 0, 5)
    assert a < 1000

    @cache
    def cheapest(x, y, n, limit):
        if not (x | y):
            return 0, ()
        count = x.bit_count() * (2 * n + 1) + y.bit_count()
        if (stop or not n) and all(t[x | y] for t in ok):
            return 2 * int(n > 0) * count, ()
        k = (len(P) + int(stop) - 1).bit_length() + price
        if not n or limit < k:
            return 10**8, ()
        choices = []
        for p in P:
            children = [
                cheapest(x & m, (y & m) | (x & ~m), n - 1, limit - k)
                for m in (63 ^ p, p, 0)
            ]
            choices.append(
                (count * k + sum(r[0] for r in children), (p, [r[1] for r in children]))
            )
        return min(choices)

    c, e = cheapest(32 | h, 0, 5, a)
    assert c <= b
    return [a, c, e]


def run(times, inputs):
    # A stop is a distinct address symbol, priced on the same alphabet.
    return [
        [h, P, quote(h, P, True, 2), quote(h, P, False, 2)]
        for h, P, *_ in old("recovery")
    ]
