"""LXI. Independent checks of a three-missing-directions projection."""

from collections import Counter
from itertools import combinations, product

from .observations import emit


def closure(k):
    V = range(1 << k)
    masks = [(1 << v) + sum(1 << (v ^ (1 << j)) for j in range(k)) for v in V]
    profiles = Counter()
    for m in range(1 << len(V)):
        if not m:
            continue
        interior = [v for v in V if masks[v] & m == masks[v]]
        b = m.bit_count() - len(interior)
        profiles[len(interior), b] += 1
    return [[*k, v] for k, v in sorted(profiles.items())]


def star():
    # Project onto W = labels 8..15, suppressing the high bit.
    groups = []
    for t in range(1, 8):
        pairs = [(1 << i) + (1 << (i ^ t)) for i in range(8) if i < (i ^ t)]
        groups.append(pairs)
    distinct = Counter()
    for p, q in combinations(groups, 2):
        for word in range(256):
            k = len(set(p).intersection(w ^ word for w in q))
            distinct[k] += 1
            assert k <= 2
    return sorted(distinct.items())


def line():
    # Representatives of the two assignments in one fibre.
    U = [0, 1, 2, 3]
    constant = {(0, 0, 0)}
    for t in U:
        move = (1, 1 << t, 1 << t)
        constant |= {
            tuple(a ^ b for a, b in zip(p, move, strict=True)) for p in list(constant)
        }

    def sizes(S):
        return [len({w[i] for w in S}) for i in range(3)]

    p = [0, 1, 2, 3]
    two = set()
    for t, b in product(p, repeat=2):
        for v in (0, 15):
            # T state with distinguished label t. Translate to B label b.
            c = (1 << 0) ^ (1 << t) ^ v
            two.add((1 << t, 0, c))
            two.add((0, 1 << b, c ^ (1 << (b ^ t))))
    assert len(two) == len(constant) == 16
    assert sizes(constant) == [2, 16, 16] and sizes(two) == [5, 5, 16]
    for t, u in combinations(U, 2):
        assert len({(1 << (b ^ t)) ^ (1 << (b ^ u)) for b in U}) == 2
    return [sorted(constant), sorted(two)]


def run():
    cuts = Counter((a ^ b ^ c) == 0 for a, b, c in combinations(range(1, 16), 3))
    assert cuts[True] == 35 and cuts[False] == 420
    four = closure(4)
    for i, b, count in four:
        if i >= 2 and b:
            assert i + b >= 8 and b >= 4
            if i + b <= 10:
                assert b >= 5
    three = closure(3)
    for i, b, count in three:
        if i and b and i + b >= 5:
            assert i + 2 * b > 8
    return {
        "cuts": [cuts[True], cuts[False]],
        "four": four,
        "three": three,
        "stars": star(),
        "labels": line(),
    }


if __name__ == "__main__":
    emit(run)
