"""Nonlinear enumerative code conditional on the first two Walsh rows."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from random import Random

from ..nineteen import trees as a


@cache
def words(delta):
    if delta.bit_count() != 8:
        raise ValueError("octets")
    octets = [[i for i in range(15) if (delta >> i & 1) == v] for v in [0, 1]]
    return tuple([sum(1 << j for j in c) for c in combinations(o, 4)] for o in octets)


def encode(x, y, z):
    left, right = words(x ^ y)
    v = a.normalize(16, x ^ z)
    return left.index(v & ~(x ^ y)) * len(right) + right.index(v & (x ^ y))


def decode(x, y, k):
    if not 0 <= k < 2450:
        raise ValueError("invalid code")
    left, right = words(x ^ y)
    i, j = divmod(k, len(right))
    return a.normalize(16, x ^ left[i] ^ right[j])


def cases():
    rng = Random(2016)
    used = {h for h, *_ in a.cases()}
    lib = a.shapes(16)
    for h in rng.sample([j for j in range(len(lib)) if j not in used], 16):
        for x in rng.sample(range(1, 32768), 2):
            y = rng.choice([z for z in range(1, 32768) if (x ^ z).bit_count() == 8])
            yield h, x, y, a.label(lib[h])


def run(times, inputs):
    panel = list(cases())
    logs = []
    example = None
    for (h, x, y, t), data in zip(panel, a.solve(panel, 0), strict=True):
        shared, *values = data
        groups = defaultdict(list)
        for i in range(0, 9800, 4):
            z, d, hop, c = values[i : i + 4]
            if decode(x, y, encode(x, y, z)) != z or a.decode(x, y, a.encode(x, y, z)) != z:
                raise ArithmeticError("code")
            groups[d, hop].append((z, c))
        z, *pairs = values[9800:]
        edges = list(zip(pairs[::2], pairs[1::2], strict=True))
        a.verify(t, (x, y, z), edges)
        assert len(edges) == next(c for group in groups.values() for w, c in group if w == z)
        equal = 0
        widths = Counter()
        for key, group in groups.items():
            prices = Counter(c for _, c in group)
            widths[max(prices) - min(prices)] += 1
            equal += sum(v * (v - 1) // 2 for v in prices.values())
            if not example and len(prices) > 1:
                example = [
                    h,
                    x,
                    y,
                    key,
                    min(group, key=lambda v: v[1]),
                    max(group, key=lambda v: v[1]),
                ]
        logs.append(
            dict(
                shape=h,
                x=x,
                y=y,
                widths=widths,
                equal_pairs=equal,
                common=shared,
                third=z,
                edges=edges,
            )
        )
    return dict(records=logs, example=example, alphabet=2450, bits=12, linear_bits=13)
