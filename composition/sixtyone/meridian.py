"""Marked block loops, including actual ruling orientations and paired characters."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import gcd

from .horizons import emit
from .meridian_higher import V


def partitions(size):
    """Unlabelled blocks on labelled coordinates, ordered by smallest member."""
    if size == 0:
        yield ()
    else:
        for p in partitions(size - 1):
            yield (*p, (size - 1,))
            for i, g in enumerate(p):
                yield (*p[:i], (*g, size - 1), *p[i + 1 :])


def blocksum(p, w, d):
    return tuple(sum(w[j] for j in c) % d for c in p)


def orbit():
    a = V[1]
    zero = [
        c
        for c in combinations_with_replacement(range(6), 3)
        if not sum(a[i] for i in c) % 33
    ]
    assert len(zero) == 6 and all(len(set(c)) < 3 for c in zero)
    assert all(
        (v[i] + v[j]) % 33 for v in V.values() for i, j in combinations(range(6), 2)
    )
    hits = Counter()
    for p in partitions(6):
        s = blocksum(p, a, 33)
        assert not sum(s) % 33
        assert all(
            blocksum(p, v, 33) == tuple(t * x % 33 for x in s) for t, v in V.items()
        )
        groups = {t: tuple(t * x % 33 for x in s) for t in V}
        assert (len(p) == 1) == (not any(s))
        assert len(p) == 1 or all(s)
        size = 33 // gcd(33, *s)
        hits[(len(p), size, len(set(groups.values())))] += 1
    assert sum(hits.values()) == 203
    return {
        "zero_triples": zero,
        "blocks_orbit_phase_labels_count": [[*k, c] for k, c in sorted(hits.items())],
    }


def orientation():
    hits = Counter()
    for p in partitions(8):
        s = blocksum(p, (1,) * 8, 2)
        assert sum(s) % 2 == 0
        hits[(len(p), sum(s))] += 1
        if not any(s):
            pairs = [(g[i], g[i + 1]) for g in p for i in range(0, len(g), 2)]
            assert len(pairs) == 4 and sorted(i for c in pairs for i in c) == list(
                range(8)
            )
            assert all(any(i in c and j in c for c in p) for i, j in pairs)
    assert sum(hits.values()) == 4140
    # Pair slopes exp(pi*i(2r+1)/2m), r mod 2m. Track branch and sign.
    branches = []
    for m in (1, 2, 3, 5):
        d = 2 * m
        for p in (
            ((0, 1), (2, 3), (4, 5), (6, 7)),
            ((0,), (1,), (2, 3), (4, 5), (6, 7)),
        ):
            phase = blocksum(p, (m,) * 8, d)
            loops = []
            for g, r in zip(p, phase):
                delta = tuple((2 * i + 1 in g) - (2 * i in g) for i in range(4))
                sign = (-1) ** (r // m)
                assert sign == (-1) ** len(g)
                assert (-1) ** sum(delta) == sign
                order = d // gcd(d, *delta)
                loops.append([delta, sign, order, sign**2])
            branches.append(
                {
                    "m": m,
                    "blocks": p,
                    "delta_label_class_order_frame_pairing": loops,
                    "planes_per_ruling": m**4,
                    "square": -2 * m**7,
                }
            )
    return {
        "blocks_odd_count": [[*k, c] for k, c in sorted(hits.items())],
        "branches": branches,
    }


def paired(d, sizes):
    """All zero-total paired block tuples by connecting opposite signs.
    Recurse on the first nonempty block, placing its opposite in any free block.
    """
    memo = {}

    def rows(count):
        if count not in memo:
            i = next((j for j, c in enumerate(count) if c), None)
            if i is None:
                return {(0,) * len(count)}
            s = set()
            for j, c in enumerate(count):
                if c <= int(i == j):
                    continue
                rest = tuple(n - int(l == i) - int(l == j) for l, n in enumerate(count))
                for u in rows(rest):
                    for a in range(1, d):
                        s.add(
                            tuple(
                                (n + a * ((l == i) - (l == j))) % d
                                for l, n in enumerate(u)
                            )
                        )
            memo[count] = s
        return memo[count]

    return rows(sizes)


def paired_test():
    result = []
    cases = [
        (3, (2,) * 3),
        (3, (2, 2, 4)),
        (3, (2, 3, 3)),
        (3, (2,) * 4),
        (4, (2,) * 4),
        (5, (2,) * 4),
        (5, (2,) * 5),
        (5, (2, 2, 2, 3, 3)),
        (6, (2,) * 4),
        (9, (2,) * 4),
        (33, (2,) * 3),
    ]
    for d, sizes in cases:
        observed = paired(d, sizes)
        p = next(x for x in range(2, d + 1) if d % x == 0)
        targets = {
            (*s, (-sum(s)) % d)
            for s in product(range(0, d, d // p), repeat=len(sizes) - 1)
        }
        missed = sorted(targets - observed)
        if p < d or len(sizes) < p or len(sizes) == p and max(sizes) > 2:
            assert not missed
        if len(sizes) == p and max(sizes) == 2 and p == d:
            assert missed == [(a,) * p for a in range(1, p)]
        assert all(
            any(v[i] and v[j] and sum(bool(x) for x in v) == 2 for v in observed)
            for i, j in combinations(range(len(sizes)), 2)
        )
        result.append([d, sizes, len(observed), p, len(targets), missed])
    return result


def run():
    """Block meridian orbit prices and complementary-plane probes on actual partitions."""
    return {
        "X33": orbit(),
        "sixfold": orientation(),
        "paired_degree_blocks_count_prime_torsion_misses": paired_test(),
    }


if __name__ == "__main__":
    emit(run)
