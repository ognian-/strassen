"""Necessary relation-component signatures after ten killed addresses."""

from collections import Counter
from itertools import combinations, product


def partitions(n, lo=2):
    if not n:
        yield ()
    for i in range(lo, n + 1):
        for rest in partitions(n - i, i):
            yield (i, *rest)


def run(times, inputs):
    result = []
    for side, cap in [(7, 1), (8, 2)]:
        rank = side - 4
        for c in range(cap + 1):
            for t in range(2 * (rank - c), 7 - c):
                for block in partitions(t):
                    if sum(i // 2 for i in block) + c < rank:
                        continue
                    choices = []
                    for b in block:
                        choices.append(
                            [(i, j) for i in range(1, b) for j in range(1, b + 1 - i)]
                        )
                    possible = [
                        v
                        for v in product(*choices)
                        if sum(min(a, b) for a, b in v) + c >= rank
                    ]
                    result.append([side, c, t, 6 - c - t, block, possible])
    # Translate one surviving address to zero. A relation in the five
    # remaining addresses is a parity constraint on all sixteen observations.
    types = Counter()
    for slots in combinations(range(1, 16), 5):
        supp = []
        for m in range(1, 32):
            z = 0
            for j, x in enumerate(slots):
                if m >> j & 1:
                    z ^= x
            if not z:
                supp.append(m.bit_count())
        types[tuple(sorted(supp))] += 1
    affine = Counter()
    for weights, count in types.items():
        affine[tuple(sorted(n + n % 2 for n in weights))] += count
    return dict(
        blocks=result, addresses=sorted(types.items()), affine=sorted(affine.items())
    )
