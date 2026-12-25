"""Minimum update cost at the full parity coordinate under XOR readout."""

from fractions import Fraction as Q

import numpy as np

from .common import old
from .graywords import graph, parity, spectrum
from .maskpolicy import walsh


def columncost(k, C):
    n = len(C)
    x = np.arange(n)
    H = np.bincount(C ^ np.roll(C, -1), minlength=n)
    F = sum(np.bincount(C ^ C[x ^ (1 << i)], minlength=n) for i in range(k))
    return (n * k - walsh(F)) // 2, (n - walsh(H)) // 2


def transform(C, labels):
    return sum(
        ((np.bitwise_count(C & m) & 1).astype(np.int64) << j)
        for j, m in enumerate(labels)
    )


def basis(k, C):
    x, y = columncost(k, C)

    def best(a, b):
        pivot = {}
        labels = []
        for i in np.lexsort((np.arange(len(C)), y, x, a * x + b * y)).tolist():
            w = i
            while w:
                h = w.bit_length() - 1
                if h in pivot:
                    w ^= pivot[h]
                else:
                    pivot[h] = w
                    labels.append(i)
                    break
            if len(labels) == k:
                break
        assert len(labels) == k
        pair = [int(x[labels].sum()), int(y[labels].sum())]
        return [*pair, labels]

    def hull(u, v):
        if u[:2] == v[:2]:
            return [u]
        a = u[1] - v[1]
        b = v[0] - u[0]
        assert a > 0 and b > 0
        z = best(a, b)
        if a * z[0] + b * z[1] == a * u[0] + b * u[1]:
            return [u, v]
        return hull(u, z)[:-1] + hull(z, v)

    front = hull(best(1, 0), best(0, 1))
    records = []
    for i, (F, S, labels) in enumerate(front):
        if i:
            a, b, _ = front[i - 1]
            switch = Q(F - a, b - S)
        else:
            switch = Q(0)
        V = transform(C, labels)
        direct = graph(k, V)
        assert direct[:2] == [F, S]
        records.append([str(switch), *direct, labels])
    return records


def run(times, inputs):
    logs = []
    for k, H in old("itineraries")["coords"]:
        M = 1 << (k - 1)
        n = M * 2
        X = np.arange(n)
        C = parity(k)
        assert graph(k, C)[:2] == H[-1][6:8][::-1]
        sign = 1 - 2 * (C >> (k - 1))
        only = (X & (M - 1)) | (C & M)
        gray = ((X & (M - 1)) ^ ((X & (M - 1)) >> 1)) | (C & M)
        base = []
        for v in (C, only, gray):
            c = graph(k, v)
            assert spectrum(v, sign) == [1, n]
            base.append(c)
        # One flip of the top output has a fixed price. The other
        # coordinates are bijective, each half traversed once in order.
        select = sum(
            int((((only ^ only[X ^ (1 << i)]) & M) != 0).sum()) for i in range(k)
        )
        changes = int((((only ^ np.roll(only, 1)) & M) != 0).sum())
        assert base[1][0] == select + n * (k - 1)
        assert base[2][1] == changes + n
        logs.append([k, base, basis(k, C), basis(k, only)])
    return logs
