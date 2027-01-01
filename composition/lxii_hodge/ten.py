"""Classify symmetry restrictions on degree-10 detectors using only the first variation."""

from collections import Counter
from itertools import combinations, permutations, product

if __package__:
    from .verify import V, chi, code, parts, types
else:
    from verify import V, chi, code, parts, types


def first_order(k, allowed):
    b = list(parts(k))
    unit = code((1,) * 6)
    packed = list(map(code, b))
    cache = {}
    masks = []
    for j, d in enumerate(packed):
        rows = []
        for v in V:
            z = d + code(v)
            if (z + 31 * unit) & (64 * unit):
                continue
            if z not in cache:
                cache[z] = sum(1 << l for l, w in enumerate(packed) if z - w in allowed)
            assert cache[z] & (1 << j)
            rows.append(cache[z] ^ (1 << j))
        masks.append(sorted(rows, key=int.bit_count))

    def solve(s):
        while s:
            old = s
            scan = s
            while scan:
                bit = scan & -scan
                j = bit.bit_length() - 1
                scan ^= bit
                if any(not (m & s) for m in masks[j]):
                    s ^= bit
            if s == old:
                break
        return s.bit_count()

    return b, solve


def main():
    allowed = {code(w) for t in types() for w in permutations(t)}
    assert len(allowed) == 557600
    b, solve = first_order(10, allowed)
    full = (1 << len(b)) - 1
    assert len(b) == 3003 and solve(full) == 2798
    groups = Counter()
    for j, d in enumerate(b):
        groups[chi(d)[:4]] |= 1 << j
    assert len(groups) == 81
    hyper = {}
    for m in product(range(3), repeat=4):
        if next((i for i in m if i), 0) != 1:
            continue
        for r in range(3):
            mask = sum(
                g
                for x, g in groups.items()
                if sum(t * i for t, i in zip(m, x)) % 3 == r
            )
            hyper[mask] = (m, r)
    assert len(hyper) == 120
    planes = {a & c for a, c in combinations(hyper, 2)} - {0}
    assert len(planes) == 1170
    assert all(solve(s) == 0 for s in planes)
    print("Degree 10: no survivors in any of 1,170 affine planes.")
    results = Counter()
    for g, (m, r) in hyper.items():
        # A normal on six exponents, with the fifth coefficient set to zero.
        v = (*m, 0, -sum(m) % 3)
        profile = tuple(sorted(Counter(v).values()))
        n = solve(g)
        results[profile, n > 0] += 1
    print(
        "Affine hyperplanes by multiplicities of normal entries and residual nonemptiness",
        sorted(results.items()),
    )
    assert sum(n for (_, has), n in results.items() if has) == 70
    print(
        "Of 120 affine hyperplanes, 70 survive the relaxed test. Whole list: 2,798 survivors."
    )


if __name__ == "__main__":
    main()
