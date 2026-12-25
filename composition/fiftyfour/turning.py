"""Rotate a marked block and price the missing trits in the inverse direction."""

from collections import Counter
from itertools import product

from ..fiftythree.spaced import offset


def inspect(n, p):
    groups = {}
    shift = {}
    sizes = Counter()
    for w in product((0, 1), repeat=n):
        u = w[:p]
        a = sum(u)
        s = sum(w)
        q = 3**s
        B = offset(w)
        D = offset(w[p:] + u)
        assert D << p == 3**a * B + ((1 << n) - q) * offset(u)
        assert (
            B % q
            == (((D % (q * 3**a)) * (1 << p) - ((1 << n) - q) * offset(u)) // 3**a) % q
        )
        x = (s, u, D % q)
        groups.setdefault(x, {})[B % q] = w
        z = (s, u, B % q)
        assert shift.setdefault(z, D % q) == D % q
    for (_, u, _), g in groups.items():
        sizes[sum(u), len(g)] += 1
    key = max(groups, key=lambda t: len(groups[t]))
    return [n, p, sorted(sizes.items()), [key, list(groups[key].items())]]


def run(times, inputs):
    log = [inspect(n, p) for n in range(2, 15) for p in range(1, n)]
    sharp = []
    for i in range(1, 11):
        u = 3**i
        n = i + 2 * u - 1
        prefix = u - 2**i
        S = set()
        for j in range(u):
            x = pow(4, j, 3 * u)
            B = (3 * prefix + (x << i)) % (3 * u)
            S.add(B)
            assert (u * x + (1 << (n - i)) * prefix) % (3 * u) == (
                u + (1 << (n - i)) * prefix
            ) % (3 * u)
        assert len(S) == u
        sharp.append([i, n, len(S)])
    return {"prices": log, "tight": sharp}
