"""Addressed erasure and hidden deletion in a serial readout."""

from itertools import product, combinations
from collections import Counter
from .common import get


def run(times, inputs):
    out = []
    for _, bank, *_ in get("digits"):
        words = [
            sum(v << j for j, v in enumerate(t)) for t in zip(*(v for v, n in bank))
        ]
        delta = {x ^ y for x, y in combinations(words, 2)}

        def safe(counts, d):
            return all(
                sum(n for j, n in enumerate(counts) if x >> j & 1) >= d for x in delta
            )

        bills = []
        for b, d in [(1, 1), (2, 2), (3, 3)]:
            # There is no need for more than d repetitions for distance d.
            opts = [row for row in product(range(b + 1), repeat=6) if safe(row, d)]
            price = min(map(sum, opts))
            bills.append([price, [r for r in opts if sum(r) == price]])
        # Hidden deletion in an ordered stream. Any successful sequence
        # must also be decodable for a known deletion.
        counts = Counter()

        def visit(t, k):
            if k:
                for i in range(min(6, 1 + len(set(t)))):
                    if ans := visit(t + [i], k - 1):
                        return ans
                return None
            if len(set(t)) < 5 or not safe([t.count(i) for i in range(6)], 2):
                return None
            counts[len(t)] += 1
            prev = set()
            for word in words:
                x = sum((word >> v & 1) << j for j, v in enumerate(t))
                sub = {
                    (x & ((1 << j) - 1)) | ((x >> (j + 1)) << j) for j in range(len(t))
                }
                if sub & prev:
                    return None
                prev.update(sub)
            return t

        for n in range(6, 11):
            if seq := visit([], n):
                break
        assert seq
        out.append([words, bills, seq, sorted(counts.items())])
    return out
