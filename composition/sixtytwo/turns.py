"""Third-order information on simple five-cube transports."""

from collections import Counter
from itertools import combinations, product

from ._write import emit

ALL = (1 << 32) - 1


def mask(i):
    return sum(1 << j for j in range(32) if (j & i).bit_count() % 2)


def linear(axis):
    return [mask(i) ^ c for i in range(1, 32) if not (i >> axis) & 1 for c in (0, ALL)]


def third():
    # A missing pair of low directions 0,1. The high directions are 2,3,4.
    high = [linear(k) for k in (2, 3, 4)]
    lows = [mask(i) ^ c for i in range(4, 32, 4) for c in (0, ALL)]
    low = {p & q for p, q in combinations(lows, 2) if (p & q).bit_count() == 8}
    assert len(low) == 28
    candidates = Counter()
    witnesses = {}
    for a, b, c in product(*high):
        # If both low flats coincide, they form disjoint square components.
        if a | b | c != ALL or a & b & c:
            continue
        region = a ^ b ^ c
        for p in sorted(low):
            q = region ^ p
            if q not in low:
                continue
            directions = [p, q, a, b, c]
            parts = []
            unseen = ALL
            while unseen:
                x = (unseen & -unseen).bit_length() - 1
                last = -1
                word = []
                while (unseen >> x) & 1:
                    unseen ^= 1 << x
                    last = next(
                        i
                        for i, d in enumerate(directions)
                        if i != last and (d >> x) & 1
                    )
                    x ^= 1 << last
                    word.append(last)
                parts.append(word)
            sizes = tuple(sorted(map(len, parts)))
            candidates[sizes] += 1
            witnesses.setdefault(sizes, parts)
    return [[list(s), n, witnesses[s]] for s, n in sorted(candidates.items())]


def path_check(word):
    x = 0
    visited = set()
    used = [[] for i in range(5)]
    for i in word:
        assert x not in visited
        visited.add(x)
        used[i].append(x & ~(1 << i))
        x ^= 1 << i
    assert x == 0
    assert all(
        not sum((x >> j) & 1 for x in hits) % 2 for hits in used for j in range(5)
    )
    return [
        [i, j, k]
        for i, hits in enumerate(used)
        for j, k in combinations(range(5), 2)
        if sum(((x >> j) & 1) * ((x >> k) & 1) for x in hits) % 2
    ]


def two():
    # High directions 3,4, both of size eight. The low edges stay in layers.
    edges = [(x, i) for i in range(3) for x in range(8) if not (x >> i) & 1]
    bank = {}
    for m in range(4096):
        deg = [0] * 8
        words = [0] * 3
        for bit, (x, i) in enumerate(edges):
            if (m >> bit) & 1:
                y = x ^ (1 << i)
                deg[x] += 1
                deg[y] += 1
                words[i] |= (1 << x) | (1 << y)
        if max(deg) > 2:
            continue
        ones = sum((v == 1) << x for x, v in enumerate(deg))
        twos = sum((v == 2) << x for x, v in enumerate(deg))
        key = (ones, twos)
        bank.setdefault(key, []).append(words)
    select = [mask(1 << j) for j in range(3)]
    tested = even = 0
    for a, b in product(linear(3), linear(4)):
        sets = []
        for k in range(4):
            one = ((a ^ b) >> (8 * k)) & 255
            none = (~(a | b) >> (8 * k)) & 255
            sets.append(
                [
                    w
                    for (o, t), v in bank.items()
                    if o == one and t & ~none == 0
                    for w in v
                ]
            )

        for s in product(*sets):
            tested += 1
            dirs = [sum(w[i] << (8 * k) for k, w in enumerate(s)) for i in range(3)] + [
                a,
                b,
            ]
            if any(d.bit_count() < 8 for d in dirs):
                continue
            if any(
                (dirs[i] & select[j]).bit_count() % 4
                for i, j in combinations(range(3), 2)
            ):
                continue
            even += 1
            start = (a & -a).bit_length() - 1
            x = start
            last = -1
            word = []
            while True:
                last = next(i for i, d in enumerate(dirs) if i != last and (d >> x) & 1)
                x ^= 1 << last
                word.append(last)
                if x == start:
                    break
            if 2 * len(word) == sum(d.bit_count() for d in dirs):
                raise AssertionError(word)
    assert tested == 208454
    return [tested, even]


def run():
    old = [0, 1, 0, 2, 0, 3, 1, 2, 4, 1, 2, 3, 1, 4, 0, 3, 4, 3, 2, 4]
    new = [
        4,
        0,
        1,
        0,
        4,
        2,
        4,
        3,
        4,
        2,
        4,
        0,
        2,
        3,
        1,
        3,
        2,
        0,
        4,
        0,
        2,
        0,
        4,
        3,
        4,
        0,
        1,
        2,
        1,
        0,
    ]
    assert all(i != 4 for i, j, k in path_check(new))
    return {
        "one_axis_failure": [new, path_check(new)],
        "shortest": [old, path_check(old)],
        "two": two(),
        "three": third(),
    }


if __name__ == "__main__":
    emit(run)
