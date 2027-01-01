"""Rational degree 18, after splitting the two nontrivial coefficient grades."""

from collections import Counter
from itertools import permutations, product

from composition.lxii_hodge.verify import EXC, V, parts

from ._write import emit


def kernel(r):
    # The labels of any two partners have identical residues.
    # Keep all six coordinates for the apolar cut.
    terms = [tuple(3 * j + r for j in w) for w in parts(6 - 2 * r)]
    labels = sorted({w for x in EXC for w in permutations(x)})
    inc = {}
    cuts = []

    def wide(w):
        return sum(x << (7 * i) for i, x in enumerate(w))

    overflow = 31 * wide([1] * 6)
    high = 64 * wide([1] * 6)
    labels = list(map(wide, labels))
    required = list(map(wide, sorted(V)))
    for i, x in enumerate(map(wide, terms)):
        zlist = []
        for t in required:
            if not (x + t + overflow) & high:
                inc[x + t] = 0
                zlist.append(x + t)
        cuts.append(zlist)
    for i, x in enumerate(map(wide, terms)):
        for t in labels:
            z = x + t
            if z in inc:
                inc[z] |= 1 << i
    adj = [
        sorted((inc[z] ^ (1 << i) for z in zs), key=int.bit_count)
        for i, zs in enumerate(cuts)
    ]

    def solve(s):
        while s:
            old = s
            scan = s
            while scan:
                bit = scan & -scan
                j = bit.bit_length() - 1
                scan ^= bit
                if any(not (m & s) for m in adj[j]):
                    s ^= bit
            if s == old:
                break
        return s

    return terms, solve


def run():
    terms, solve = kernel(0)
    whole = [[len(terms), solve((1 << len(terms)) - 1).bit_count()]]
    for r in [1, 2]:
        b, f = kernel(r)
        whole.append([len(b), f((1 << len(b)) - 1).bit_count()])
    vectors = [tuple(x // 3 for x in t) for t in terms]

    def bound(values):
        for k in sorted(set(values)):
            size = solve(sum(1 << j for j, x in enumerate(values) if x <= k))
            if size:
                return k, size.bit_count()
        raise AssertionError

    stats = {}
    for i in range(1, 63):
        if not (i & 31) in (0, 1, 3, 7, 5, 11, 15, 31):
            continue
        stats[str(i)] = bound(
            [sum(x for j, x in enumerate(v) if (i >> j) & 1) for v in vectors]
        )
    stats["number"] = bound([sum(bool(x) for x in v) for v in vectors])
    stats["largest"] = bound([max(v) for v in vectors])
    stats["square"] = bound([sum(x * x for x in v) for v in vectors])
    residues = {}
    for p in (2, 3):
        counts = Counter()
        for u in product(range(p), repeat=5):
            if next((x for x in u if x), 0) != 1:
                continue
            masks = [0] * p
            for j, v in enumerate(vectors):
                k = sum(x * y for x, y in zip(u, v[:5])) % p
                masks[k] |= 1 << j
            for m in masks:
                live = solve(m)
                assert all(not v[5] for j, v in enumerate(vectors) if live >> j & 1)
                counts[live.bit_count()] += 1
        residues[str(p)] = sorted(counts.items())
    return {"whole": whole, "bounds": stats, "extra_congruences": residues}


if __name__ == "__main__":
    emit(run)
