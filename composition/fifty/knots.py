"""Leading quadratic part of the cyclic Magnus series."""

from collections import Counter
from itertools import permutations

from ..fortyeight.knots import commutator, cyclic, inverse, magnus, reduce_word


def run(times, inputs):
    hist = Counter()
    first = {}
    cases = []
    periods = (4, 6, 9, 3)
    for skip in range(len(periods)):
        for order in permutations(range(len(periods))):
            for t in (0, 1, 6, 12, 18):

                def based(i, z, *, order=order, skip=skip):
                    j = i if not z else order[i]
                    w = commutator((1 + sum(periods[:j]) + z % periods[j],), (30 + j,))
                    a = (40 + int(i == skip),)
                    return a + w + inverse(a)

                A = [based(i, 0) for i in range(len(periods))]
                B = [based(i, t or 36) for i in range(len(periods))]
                x = reduce_word(inverse(sum(A, ())) + sum(B, ()))
                y = reduce_word(sum((inverse(a) + b for a, b in zip(A, B)), ()))
                if cyclic(x) == cyclic(y):
                    hist[0] += 1
                    continue
                X, Y = magnus(x, 4), magnus(y, 4)

                def part(L, n):
                    return Counter({w: c for w, c in L.items() if len(w) == n and c})

                assert all(part(X, j) == part(Y, j) for j in (1, 2, 3))

                lead = next(j for j in (2, 3, 4) if part(X, j) or part(Y, j))
                for degree in range(lead + 4, 9):
                    if degree - lead > 4:
                        X, Y = magnus(x, degree - lead), magnus(y, degree - lead)
                    z = Counter()
                    for L, k in [(X, 1), (Y, -1)]:
                        for i in range(lead, degree - lead + 1):
                            for u, a in part(L, i).items():
                                for v, b in part(L, degree - i).items():
                                    w = u + v
                                    z[min(w[h:] + w[:h] for h in range(len(w)))] += (
                                        k * a * b
                                    )
                    if any(z.values()):
                        key = min(w for w, k in z.items() if k)
                        assert z[key] % 2 == 0
                        hist[degree] += 1
                        cases.append([skip, order, t, lead, degree])
                        first.setdefault(degree, [skip, order, t, key, z[key], 2, lead])
                        break
                    assert lead >= 3
                else:
                    raise AssertionError
    return [dict(hist), first, cases]
