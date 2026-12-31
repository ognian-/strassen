"""Low directed price forces a small perturbation of a signed isometry."""

from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftysix.commonorbit import signvec, support, transfers


def flats():
    n = 0
    for a, b, c in combinations(range(1, 64), 3):
        if b > a ^ b or c > min(a ^ c, b ^ c, a ^ b ^ c):
            continue
        L = (0, a, b, a ^ b, c, a ^ c, b ^ c, a ^ b ^ c)
        for t in range(64):
            if all(t < t ^ x for x in L[1:]):
                n += 1
                yield [t ^ x for x in L]
    assert n == 11160


def run(times=None, inputs=None):
    f = signvec(transfers()["01022313324"][7], 0, 64)
    X = reduce(xor, [x for x in range(64) if f[x] < 0])
    assert X == 13
    # Offset 128, packed in eight-bit lanes. Subtractions are ordinary
    # arithmetic since all final Walsh entries lie in [-64,64].
    unit = sum(1 << (8 * i) for i in range(64))
    H = 128 * unit
    A = [
        v * sum((-1) ** ((i & j).bit_count()) << (8 * j) for j in range(64))
        for i, v in enumerate(f)
    ]
    B = H + sum(A)

    def score(p):
        x = p ^ H
        return ((x | ((x | H) - unit)) & H).bit_count()

    assert score(B) == support(f)
    price = [65]
    low = [65]
    N = 0
    for i, j, k in combinations(range(64), 3):
        a = i ^ j ^ k ^ X
        v = B - 2 * (A[i] + A[j] + A[k])
        for r in range(k + 1, 64):
            s = a ^ r
            if s <= r:
                continue
            N += 1
            q = score(v - 2 * (A[r] + A[s]))
            if q < price[0]:
                price = [q, [i, j, k, r, s]]
            if q < 24:
                E = [i, j, k, r, s]
                charge = 30 - 2 * sum(
                    (x ^ y).bit_count() == 1 for x, y in combinations(E, 2)
                )
                low = min(low, [charge, q, E])
    assert support([-v if i in price[1] else v for i, v in enumerate(f)]) == price[0]
    # Exactly eight single edits. The paired difference is zero there.
    # After removing those eight, its remaining sign XOR forces any extra toggle.
    best = [[65], [65]]
    tested = [0, 0]
    for C in flats():
        v = B - sum(A[i] for i in C)
        t = reduce(xor, (i for i in C if f[i] < 0), X)
        if not t:
            best[0] = min(best[0], [score(v), C])
            tested[0] += 1
        if t not in C:
            best[1] = min(best[1], [score(v - 2 * A[t]), C, t])
            tested[1] += 1
    for i, (q, C, *T) in enumerate(best):
        assert len(T) == i
        assert (
            support([0 if x in C else (-v if x in T else v) for x, v in enumerate(f)])
            == q
        )
    return {"vertical": [N, price, low], "singles": [tested, best]}
