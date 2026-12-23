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
                d = next((k for k in (3, 4, 5) if magnus(x, k) != magnus(y, k)), 0)
                key = x == y, cyclic(x) == cyclic(y), d
                hist[key] += 1
                examples.setdefault(key, [skip, order, t])
    return [[k, hist[k], examples[k]] for k in sorted(hist)]
