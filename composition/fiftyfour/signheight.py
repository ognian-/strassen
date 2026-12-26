"""Measure the exact height obstruction on all 340 earlier lists."""

from collections import Counter

from ._heights import compress, sign
from ._paired import canonical, check, height, sampled


def run(times, inputs):
    hist = Counter()
    records = []
    for c, G, X, Y in sampled():
        F, cert = sign(G, canonical(c))
        if F is not None:
            check(c, F, G)
            assert height(F) == 1
            cert["list"] = compress(F)
        hist[len(c), int(F is None)] += 1
        records.append(cert)
    return {
        "by_pairs": [[h, hist[h, 0], hist[h, 1]] for h in range(1, 5)],
        "records": records,
    }
