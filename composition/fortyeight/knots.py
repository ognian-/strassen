"""Only two factors use the same stem. Compare cyclic classes separately."""

from collections import Counter

from ..route_words import commutator, inverse, magnus, reduce_word


def cyclic(x):
    while x and x[0] == -x[-1]:
        x = x[1:-1]
    return min((x[i:] + x[:i] for i in range(len(x))), default=())


def run(times, inputs):
    from .common import old

    log = []
    periods = (4, 6, 9)
    for key, n, (skip, order, t) in old("knots"):

        def based(i, z, *, order=order, skip=skip):
            j = i if not z else order[i]
            w = commutator((1 + sum(periods[:j]) + z % periods[j],), (30 + j,))
            a = (40 + int(i == skip),)
            return a + w + inverse(a)

        A = [based(i, 0) for i in range(3)]
        B = [based(i, t or 36) for i in range(3)]
        x = reduce_word(inverse(sum(A, ())) + sum(B, ()))
        y = reduce_word(sum((inverse(a) + b for a, b in zip(A, B)), ()))

        def read(w, *, key=key, n=n):
            z = Counter()
            for a, b in magnus(w, 8 if n == 3 and not key[1] else 6).items():
                if a:
                    z[cyclic(a)] += b
            return z

        u, v = read(x), read(y)
        diff = (u - v) + (v - u)
        first = min(diff, key=lambda a: (len(a), a)) if diff else ()
        j = next((k + 1 for k, t in enumerate(x) if abs(t) == 40), 0)
        shifted = x[j:] + x[:j]
        assert read(shifted) == u

        def degree(a, b):
            p, q = magnus(a, 6), magnus(b, 6)
            return min(
                (len(w) for w in set(p) | set(q) if p.get(w, 0) != q.get(w, 0)),
                default=None,
            )

        log.append(
            [
                key,
                n,
                len(first),
                first,
                u[first],
                v[first],
                degree(x, y),
                degree(shifted, y),
            ]
        )
    return log
