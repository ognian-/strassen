"""Finite tests of attachment decoders using the signed current coefficient."""

from itertools import permutations, product

from ..chiral_pilot import bracket, matrix
from ..geometry import indices
from ..nineteen.chiral import control


def read(m, key, extra=0):
    d, i, j = key
    if i == j:
        return 0
    k = (d | extra).bit_count()
    return (2**i - 2**j) * 2 ** (k - 2) * 3 ** (m - k)


def attach(key, h, left):
    d, i, j = key
    if i == j:
        return key
    return (d | 1 << h, j, i) if left else (d | 1 << h, i, j)


def family(m):
    keys = [(0, 0, 0)] + [(s, i, j) for s in range(1 << m) for i, j in permutations(indices(s), 2)]
    rows = [[read(m, key), *[read(m, key, 1 << h) for h in range(m)]] for key in keys]
    full = (1 << m) - 1
    sizes = {}
    for mask in range(full + 1):
        ids = [0, *[i + 1 for i in indices(mask)]]
        sizes[mask] = len({tuple(r[k] for k in ids) for r in rows})
    winner = min((k for k in sizes if sizes[k] == len(keys)), key=lambda k: (k.bit_count(), k))
    # Every singleton can recur on either side. Disjoint currents multiply
    # to zero, and swapping the side reverses the ordered pair.
    count = 0
    for key in keys:
        for i, j, left, right in product(range(m), range(m), range(2), range(2)):
            new = attach(attach(key, i, left), j, right)
            assert read(m, new) == (-1) ** (left + right) * read(m, key, 1 << i | 1 << j)
            count += 1
    return dict(
        m=m,
        n=len(keys),
        best=[max(x for k, x in sizes.items() if k.bit_count() == i) for i in range(m + 1)],
        probes=list(indices(winner)),
        tests=count,
    )


def replay():
    # Weighted direct sum over all (T,U) at five labels. Include repeated
    # slots, attachment on the left, and cancellations across different T.
    m = 5
    counts = [0, 0, 0]
    for i, j, k in product(range(m), repeat=3):
        data = [0, 0, 0]
        for t in range(32):
            for u in range(1, 32):
                if u & ~t:
                    continue
                a, b, c = [matrix(t, u, h) for h in (i, j, k)]
                ab = bracket(a, b)
                z = [bracket(ab, c), bracket(bracket(b, c), a), bracket(bracket(c, a), b)]
                if any(map(sum, zip(*z))) or any(bracket(ab, bracket(b, c))):
                    raise ArithmeticError("bracket")
                for h, v in enumerate([ab, z[0], bracket(c, ab)]):
                    data[h] += u * v[1]
                counts[0] += 1
                counts[1] += i == j or j == k or i == k
        key = (1 << i | 1 << j, i, j)
        if data != [read(5, key), read(5, key, 1 << k), -read(5, key, 1 << k)]:
            raise ArithmeticError("read")
        counts[2] += 1
    return counts


def run(times, inputs):
    return dict(records=[family(m) for m in range(3, 8)], matrices=replay(), controls=control())
