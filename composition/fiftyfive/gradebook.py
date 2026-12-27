"""Fresh Boolean outcomes for a previously priced, fixed menu of rotations."""

from statistics import median_low

from sympy import isprime

from ..fortyseven.common import past
from ..six.yields import base


def book():
    return past(54, "pricebook")["book"]


def bind(new, conditional=False):
    old = {(r[0], r[1]): r for r in book()}
    out = []
    for d, k, t in new["labels"]:
        _, _, S, C, F, _ = old[d, k - 512]
        G = F
        if conditional:
            tariff = new["tariff"][d - 4]
            G = [[tariff[int(h, 16) >> j & 1] for j in range(len(C))] for h in t]
        out.append([d, k, S, C, G, t])
    return out


def run(times, inputs):
    tariff = []
    data = book()
    for d in (4, 5):
        prices = [[], []]
        for j, s, _, C, F, M in data:
            if j != d or s < 5232:
                continue
            for row, t in zip(F, M, strict=True):
                for i, v in enumerate(row):
                    prices[int(t, 16) >> i & 1].append(v)
        tariff.append([median_low(a) for a in prices])
    labels = []
    hits = [0, 0]
    for d, s, _, C, F, _ in data:
        if s < 5232:
            continue
        k = s + 512
        assert k >= 5744 and base(d, k + 31) + 511 < 2**64
        result = []
        for i in range(k, k + 32):
            h = sum(int(isprime(base(d, i) + c)) << j for j, c in enumerate(C))
            result.append(hex(h))
            hits[0] += h.bit_count()
            hits[1] += len(C)
        labels.append([d, k, result])
    return {"labels": labels, "tariff": tariff, "hits": hits}
