"""Only two factors use the same stem. Compare cyclic classes separately."""

from collections import Counter
from itertools import permutations

from ..route_words import commutator, inverse, magnus, reduce_word


def cyclic(x):
    while x and x[0] == -x[-1]:
        x = x[1:-1]
    return min((x[i:] + x[:i] for i in range(len(x))), default=())


def run(times, inputs):
    hist = Counter()
    examples = {}
    periods = (4, 6, 9)
    for skip in range(3):
        for order in permutations(range(3)):
            for t in range(36):

                def based(i, z):
                    j = i if not z else order[i]
                    w = commutator((1 + sum(periods[:j]) + z % periods[j],), (30 + j,))
                    a = (40 + int(i == skip),)
                    return a + w + inverse(a)

                A = [based(i, 0) for i in range(3)]
                B = [based(i, t or 36) for i in range(3)]
                x = reduce_word(inverse(sum(A, ())) + sum(B, ()))
                y = reduce_word(sum((inverse(a) + b for a, b in zip(A, B)), ()))

                def read(w):
                    s = magnus(w, 4)
                    z = Counter()
                    for a, b in s.items():
                        if len(a) == 4:
                            z[cyclic(a)] += b
                    return s, z

                u, v = read(x), read(y)
                j = (
                    x.index(next(t for t in x if abs(t) == 40)) + 1
                    if any(abs(t) == 40 for t in x)
                    else 0
                )
                r = read(x[j:] + x[:j])
                assert r[1] == u[1]
                key = (
                    x == y,
                    cyclic(x) == cyclic(y),
                    u[0] == v[0],
                    u[1] == v[1],
                    r[0] == v[0],
                    u[0] == r[0],
                )
                hist[key] += 1
                examples.setdefault(key, [skip, order, t])
    return [[k, hist[k], examples[k]] for k in sorted(hist)]
