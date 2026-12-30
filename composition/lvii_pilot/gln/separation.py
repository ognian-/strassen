"""Falsification controls for the strengthened algebraic twist lemma."""

from collections import defaultdict
from itertools import combinations_with_replacement, product
from math import gcd


def marker(w, bits):
    # The first bits enumerate finite Walsh characters, repeating infinitely.
    v = ((w + 1) & -(w + 1)).bit_length() - 1
    # Large places are sparse. Materialize only the requested window.
    extra = 7 << (w + 1) if w + 1 < bits else 0
    return (v | extra) & ((1 << bits) - 1)


def value(w, x, blind):
    return (
        -1
        if (not blind or w) and (marker(w, x.bit_length()) & x).bit_count() % 2
        else 1
    )


def mask(i, t):
    return t & sum(1 << j for j in range(i, t.bit_length(), 3))


def family(d=5, blind=False):
    """Finite windows of the infinite three-label strictness example."""
    words = range(2**d)
    places = range(d + 3)
    count = 0
    for w in places:
        vals = [value(w, x, blind) for x in words]
        assert all(vals[x ^ y] == vals[x] * vals[y] for x in words for y in words)
        # One unit bit per colour tests the local order, outside the place.
        for i, j in product(range(3), repeat=2):
            if i == j:
                continue
            t = 1 << (w + 1 + (j - w - 1) % 3)
            assert not (t >> w) & 1
            assert (value(w, mask(i, t), blind) != value(w, mask(j, t), blind)) == bool(
                w or not blind
            )
        for t in words:
            D = [mask(i, t) for i in range(3)]
            if (t >> w) & 1:
                continue
            assert not any((x >> w) & 1 for x in D)
            left = sorted((1 << i) * vals[x] for i, x in enumerate(D))
            targets = [2, 1, 4] if blind and w == 0 else [1, 2, 4]
            assert left == sorted(y * vals[x] for x, y in zip(D, targets, strict=True))
            count += 1
    # Every pattern recurs. Exhibit two disjoint complete sets of places.
    reps = []
    for offset in (2 * d + 1, 4 * d + 1):
        reps.extend(((offset | 1) << v) - 1 for v in words)
    assert len(set(reps)) == 2 * len(words)
    assert [marker(w, d) for w in reps] == list(words) * 2
    chars = [[value(w, x, blind) for x in words] for w in reps[: len(words)]]
    for i, a in enumerate(chars):
        for j, b in enumerate(chars):
            assert sum(x * y for x, y in zip(a, b, strict=True)) == len(words) * (
                i == j
            )
    # A two-element quotient has no two nonzero elements with nonzero sum.
    assert not any(a and b and (a ^ b) for a, b in product([0, 1], repeat=2))
    return {
        "blind": blind,
        "words": len(words),
        "walsh_rows": len(chars),
        "packet_checks": count,
        "singleton_orders": [1 if blind else 2] + [2] * (d + 2),
    }


def measurement(h, phases, lists, times):
    return tuple(
        tuple(
            sorted(
                (orbit, (x + u * t) % h)
                for u, items in zip(phases, lists, strict=True)
                for orbit, x in items
            )
        )
        for t in times
    )


def compositions(total, n):
    if n == 1:
        yield (total,)
    else:
        for i in range(total + 1):
            for v in compositions(total - i, n - 1):
                yield (i, *v)


def local(h, phases, mass):
    """Exhaust all nonnegative multisets in two disjoint full orbits."""
    atoms = list(product(range(2), range(h)))
    n = len(phases)
    hists = [list(combinations_with_replacement(atoms, d)) for d in range(mass + 1)]
    signatures = defaultdict(list)
    for sizes in compositions(mass, n):
        for ls in product(*(hists[r] for r in sizes)):
            signatures[measurement(h, phases, ls, range(h))].append(sizes)
    fixed = set()
    free = set()
    for block in signatures.values():
        if len(block) > 1:
            free.update(block)
            fixed.update(k for k in set(block) if block.count(k) > 1)
    sizes = set(compositions(mass, n))
    for op, bad in [(min, fixed), (max, free)]:
        pred = {
            r
            for r in sizes
            if any(
                h // gcd(h, u - phases[j]) <= op(r[i], r[j])
                for i, u in enumerate(phases)
                for j in range(i)
            )
        }
        assert pred == bad
    return {
        "period": h,
        "phases": phases,
        "mass": mass,
        "candidates": sum(map(len, signatures.values())),
        "patterns": len(sizes),
        "fixed": len(sizes - fixed),
        "free": len(sizes - free),
    }


def panel(h, r):
    """Three distinct phases and fixed labelled sizes. Test the target list."""
    counts = (r, 2 * r, r)
    phases = (0, 1, 2)
    atoms = [(0, j) for j in range(h)]
    lookup = {}
    first = None
    for ls in product(*(combinations_with_replacement(atoms, d) for d in counts)):
        key = measurement(h, phases, ls, range(3))
        if key in lookup and lookup[key] != ls[2]:
            first = [lookup[key], ls[2]]
            break
        lookup[key] = ls[2]
    # In this small fixed-mass domain the bound guarantees injectivity.
    if h // gcd(h, 2) > r:
        assert first is None
    return {"period": h, "rank": r, "checked_keys": len(lookup), "collision": first}


def two_fail(h):
    """Two diagonal powers fail even on rank-one products in a 2-by-2 array."""
    z = 2 * h
    assert h > 2
    # Exponent 2 represents a primitive h-th root, exponent h represents -1.
    left = ([0, h], [0, (h + 2) % z])
    right = (left[0], [(j + h) % z for j in left[1]])

    def tup(data):
        return [((0, (i + j) % z),) for i, j in product(*data)]

    g = (4, 2, 2, 0)
    a = measurement(z, g, tup(left), range(3))
    b = measurement(z, g, tup(right), range(3))
    assert a[:2] == b[:2] and a[2] != b[2]
    return {"period": h, "first_different": 2, "main": [tup(left)[0], tup(right)[0]]}


def run():
    return {
        "examples": [family(blind=b) for b in (False, True)],
        "all_powers": [
            local(h, g, r)
            for h, g in [
                (2, (0, 1)),
                (2, (0, 1, 1)),
                (3, (0, 1, 2)),
                (4, (0, 1, 2)),
                (6, (0, 2, 3)),
            ]
            for r in range(1, 5)
        ],
        "three": [
            panel(h, r) for h, r in [(3, 1), (4, 1), (5, 1), (3, 2), (4, 2), (5, 2)]
        ],
        "two": [two_fail(h) for h in (3, 4, 5, 11, 101)],
    }
