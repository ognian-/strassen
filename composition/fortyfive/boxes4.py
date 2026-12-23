"""Can four parity boxes agree outside three cells?"""

from collections import Counter
from itertools import combinations, product


def run(times, inputs):
    # Any 4-box factorization places the first-axis slices in the span
    # of four rank-one matrices. Extend a basis with those very matrices.
    products = {
        sum(b << (4 * j) for j in range(4) if a >> j & 1)
        for a, b in product(range(1, 16), repeat=2)
    }
    target = [
        16 * (2 * i + j) + 4 * (2 * j + k) + 2 * i + k
        for i, j, k in product(range(2), repeat=3)
    ]

    def span(m):
        S = {0}
        for v in m:
            if v not in S:
                S |= {v ^ x for x in S}
        return S

    def test(S):
        if span(products & S) == S:
            return True
        if len(S) == 16:
            return False
        return any(test(S | {x ^ v for x in S}) for v in products - S)

    def slices(m, k):
        r = [0] * 4
        for z in m:
            w = (z >> (2 * k)) | ((z & ((1 << (2 * k)) - 1)) << (6 - 2 * k))
            r[w & 3] ^= 1 << (w >> 2)
        return span(r)

    hist = Counter()
    for d in range(4):
        for errors in combinations(range(64), d):
            m = set(target) ^ set(errors)
            g = max((slices(m, k) for k in range(3)), key=len)
            hist[d, len(g)] += 1
            assert not test(g), errors
    # A signed realization with four unit corrections.
    assert len(set(target)) == 8
    return dict(
        rejected=sorted(hist.items()), singletons=target[:4], corrections=target[4:]
    )
