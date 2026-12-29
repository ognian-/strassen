"""Labelled Smith tests on the full dyadic gain graphs."""

from itertools import product

import numpy as np

from ..fiftysix import gainlaw as g
from ..fortyseven.common import past
from .gainprojection import source

MOD = 1 << 64


def reduce(rows):
    a = np.array(rows, dtype=np.uint64)
    labels = list(range(len(rows)))
    kept = []
    orders = []
    zero = np.uint64(0)
    while a.size:
        # The greatest possible pivot order in this implementation is 63.
        d = (zero - a) & a
        low = int(np.bitwise_or.reduce(d, axis=None))
        if not low:
            break
        j = np.argmax(d == np.uint64(low & -low))
        r, c = map(int, divmod(j, a.shape[1]))
        v = int(a[r, c])
        s = (v & -v).bit_length() - 1
        orders.append(s)
        kept.append(labels[r])
        V = a[r].copy()
        a[r] = a[-1]
        labels[r] = labels[-1]
        labels.pop()
        a = a[:-1]
        factor = (a[:, c] >> s) * np.uint64(pow(v >> s, -1, MOD))
        a -= factor[:, None] * V[None, :]
        assert not a[:, c].any()
        a[:, c] = a[:, -1]
        a = a[:, :-1]
    return kept, orders


def full(k, beta):
    degrees = list(product(range(k), repeat=2))

    def row(x):
        y = g.chart(x, beta, MOD)
        a = [pow(x, i, MOD) for i in range(k)]
        b = [pow(y, i, MOD) for i in range(k)]
        return [(a[i] * b[j]) % MOD for i, j in degrees]

    old = [0]
    labels = [0]
    for depth in range(1, 2 * k * k + 1):
        inputs = [2 * x + e for x in labels for e in (0, 1)]
        keep, profile = reduce([row(x) for x in inputs])
        if profile == old:
            assert len(profile) == k * k and profile[-1] < 64
            return [depth - 1, profile, labels]
        old = profile
        labels = [inputs[i] for i in keep]
    raise AssertionError


def run(times, inputs):
    data = {}
    for k in range(2, 11):
        R = {}
        for u in [*range(3, 11), None]:
            beta = (-2) % MOD if u is None else g.phase(*source(u), 64)
            R[str(u)] = full(k, beta)
            if k <= 4 and u in (3, 5, None):
                assert R[str(u)][1] == g.tower(k, beta, 64)["orders"]
        R["control"] = full(k, g.phase(-1, 2, 64))
        if k <= 6:
            assert (
                R["control"][1] == past(56, "gainlaw")[f"degree{k}"]["-1/2"]["orders"]
            )
        data[k] = R
    return data
