"""Measure slice classification with cold canonicalization and a frozen hot list."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from ..fortysix.boxes import basis
from .common import past


def run(times, inputs):
    base = past(45, "boxes4")
    target = set(base["singletons"] + base["corrections"])
    stream = []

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
                stream.append(S)
                if not test(S):
                    break
    ans = list(map(test, stream))
    logs = []
    for rep in range(3):
        for tag in ("direct", "all", "frequent")[rep:] + ("direct", "all", "frequent")[
            :rep
        ]:
            now = perf_counter()
            hot = None
            if tag == "frequent":
                hot = {
                    k
                    for k, n in Counter(tuple(sorted(q)) for q in stream).items()
                    if n >= 3
                }
            setup = perf_counter() - now
            bank = {}
            probes = 0
            dates = []
            for _ in range(3):
                now = perf_counter()
                out = []
                for S in stream:
                    if tag == "direct":
                        out.append(test(S))
                        continue
                    k = tuple(sorted(S))
                    probes += 1
                    if k in bank:
                        out.append(bank[k])
                        continue
                    out.append(test(S))
                    if hot is None or k in hot:
                        bank[k] = out[-1]
                dates.append(perf_counter() - now)
                assert out == ans
            logs.append([rep, tag, setup, len(bank), probes, dates])
    return [len(stream), sum(ans), logs]
