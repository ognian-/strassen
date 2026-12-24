"""Test online admission and payload-limited eviction on disjoint error sizes."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from ..fortysix.boxes import basis
from .common import past


def run(times, inputs):
    base = past(45, "boxes4")
    target = set(base["singletons"] + base["corrections"])
    stream = [[], []]

    def test(S):
        return (
            len(
                basis(
                    [
                        x
                        for x in S
                        if x and len({x >> j & 15 for j in range(0, 16, 4)} - {0}) == 1
                    ]
                )
            )
            == 16
        )

    for d in range(4):
        for errors in combinations(range(64), d):
            for k in range(3):
                r = [0] * 4
                for z in target.symmetric_difference(errors):
                    a = ((z >> 2 * k) | (z << (6 - 2 * k))) & 63
                    r[a & 3] ^= 1 << (a >> 2)
                S = basis(r)
                if len(S) != 16:
                    continue
                stream[int(d == 3)].append(S)
                if not test(S):
                    break
    from collections import OrderedDict
    from struct import pack

    train, held = stream

    def key(S):
        return pack("<16H", *sorted(S))

    scores = Counter(map(key, train))
    fee = 36 * len(scores)
    t0 = perf_counter()
    ref = list(map(test, held))
    direct = perf_counter() - t0
    rows = []
    for cap in (4096, 65536, 262144):
        for mode in ("all", "train", "second"):
            start = perf_counter()
            bank = OrderedDict()
            hits = evictions = counts = 0
            limit = (cap - (fee if mode == "train" else 0)) // 41
            if limit < 0:
                continue
            for S, y in zip(held, ref):
                k = key(S)
                v = bank.pop(k, None)
                if v is not None and v != 2:
                    hits += 1
                elif mode == "second" and v is None:
                    v = 2
                    counts += 1
                    assert test(S) == y
                else:
                    v = int(test(S))
                    assert y == v
                    if mode == "train" and scores[k] < 2:
                        continue
                if v != 2:
                    assert v == y
                bank[k] = v
                if len(bank) > limit:
                    bank.popitem(last=False)
                    evictions += 1
            rows.append(
                [cap, mode, len(bank), hits, evictions, counts, perf_counter() - start]
            )
    return [
        len(train),
        len(held),
        len(scores),
        fee,
        direct,
        len(set(scores) & set(map(key, held))),
        rows,
    ]
