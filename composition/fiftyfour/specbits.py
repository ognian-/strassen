"""Independent eight-name graph check via all binary edge subsets in packed words."""

from collections import Counter
from itertools import product
from math import comb

import numpy as np

from ..fortyseven.common import get


def census(n, p):
    E = [(i, j) for j in range(p, n) for i in range(j)]
    count = 1 << (len(E) - 6)
    ok = np.zeros(count, np.uint64)
    for t in product(range(3), repeat=n - p):
        c = (*range(p), *t)
        m = sum(1 << j for j, (u, v) in enumerate(E) if c[u] != c[v])
        ok[m // 64] |= 1 << (m % 64)
    small = [((1 << 64) - 1) // ((1 << (1 << j)) + 1) for j in range(6)]
    for j, L in enumerate(small):
        ok |= (ok >> (1 << j)) & L
    for j in range(len(E) - 6):
        Z = ok.reshape((-1, 2, 1 << j))
        Z[:, 0] |= Z[:, 1]
    result = ~ok
    for j, L in enumerate(small):
        result &= (ok << (1 << j)) | L
    for j in range(len(E) - 6):
        Y = result.reshape((-1, 2, 1 << j))
        Z = ok.reshape((-1, 2, 1 << j))
        Y[:, 1] &= Z[:, 0]
    C = Counter()
    for i in np.flatnonzero(result).tolist():
        x = int(result[i])
        while x:
            m = (i << 6) + ((x & -x).bit_length() - 1)
            C[m.bit_count()] += 1
            x &= x - 1
    return C


def run(times, inputs):
    hist = get("forests", inputs)["census"]
    ctrl = Counter()
    for row, H, _ in get("cores", inputs):
        for d, c in H.items():
            ctrl[int(d)] += comb(8, row[0]) * c
    out = []
    for p in (0, 2, 3):
        C = census(8, p)
        if p == 0:
            assert C == ctrl
        else:
            assert C == {
                q: v for (n, t, q, e), v in hist if n == 8 and p == t and not e
            }
        out.append([p, 1 << (28 - comb(p, 2)), sorted(C.items())])
    return out
