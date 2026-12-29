"""Bounds and witnesses for loss of five labelled gap or displacement dates."""

from functools import cache
from itertools import combinations, permutations, product

from ..fiftysix.fourlost import profile, residue, trail
from ..fortyseven.common import get

REQUIRES = ("offsetloss",)


def maximal(sets):
    kept = []
    for z in sorted(set(sets), key=lambda q: (-q.bit_count(), q)):
        if not any(z & t == z for t in kept):
            kept.append(z)
    return kept


@cache
def ranks(k, d, cyclic):
    """Families of possible non-d hole sets. d=5 also covers every d>=5."""
    keys = list(combinations(range(5), 5 - k))
    if d == 1:
        return keys, [(1 << len(keys)) - 1]
    if k == 1:
        return keys, [
            sum(
                1 << j for j, x in enumerate(keys) if i not in x or (i + 1) % 5 not in x
            )
            for i in range(5)
        ]
    masks = set()
    for vals in product(range(d), repeat=5):
        allowed = 0
        for j, idx in enumerate(keys):
            offsets = {(vals[t] - i) % d for i, t in enumerate(idx)}
            if len(offsets) == 1 if cyclic else offsets == {0}:
                allowed |= 1 << j
        masks.add(allowed)
    if not cyclic:
        masks = {
            sum(
                1 << keys.index(tuple(sorted((t + r) % 5 for t in idx)))
                for j, idx in enumerate(keys)
                if mask >> j & 1
            )
            for mask in masks
            for r in range(5)
        }
    return keys, maximal(masks)


@cache
def words(shape):
    return sorted(
        set(permutations(tuple(i for i, k in enumerate(shape) for _ in range(k))))
    )


@cache
def filters(shape, i, d, special):
    w = words(shape)
    keys, masks = ranks(shape[i], d, special)
    ints = [keys.index(tuple(t for t, x in enumerate(row) if x != i)) for row in w]
    return [sum(1 << j for j, z in enumerate(ints) if mask >> z & 1) for mask in masks]


def upper(shape):
    total = len(words(shape))
    groups = {}
    # A singleton of value >1 needs just the two-end rule. Label all
    # such symbols by 5 when their exact value does not matter.
    for lengths in product(*(range(1, 6) if k > 1 else (1, 5) for k in shape)):
        if any(lengths.count(d) > 1 for d in range(1, 5)):
            continue
        for spec in [-1, *range(len(shape))]:
            if spec >= 0:
                if lengths[spec] == 1:
                    continue
                if any(
                    k % d
                    for i, (k, d) in enumerate(zip(shape, lengths, strict=True))
                    if spec != i
                ):
                    continue
            R = [(1 << total) - 1]
            for i, d in enumerate(lengths):
                if d != 1:
                    F = filters(shape, i, d, spec == i)
                    R = maximal(z & r for z in F for r in R)
            count = R[0].bit_count()
            assert count <= 6
            label = "monochrome" if spec >= 0 else "anchored"
            groups.setdefault(label, []).append((count, lengths, spec))
    return {name: [len(L), max(L)] for name, L in groups.items()}


def finite(n):
    best = [0] * 4
    first = [None] * 4
    for s in range(2, n):
        data = []
        for t in combinations(range(n), s):
            g, r = profile(n, t)
            if min(g) < max(g):
                data.append((t, g, r, residue(t)))
        for K in combinations(range(n), n - 5):
            H = [{} for _ in best]
            for t, g, r, z in data:
                A = tuple(g[i] for i in K)
                B = tuple(r[i] for i in K)
                for i, key in enumerate((A, (A, z), B, (B, z))):
                    H[i].setdefault(key, []).append(t)
            for i, c in enumerate(H):
                v = max(c.values(), key=len, default=[])
                if len(v) > best[i]:
                    best[i] = len(v)
                    first[i] = [K, v]
    assert all(x <= a for x, a in zip(best, [8, 6, 6, 6], strict=True))
    return {"n": n, "max": best, "first": first}


def bundle(parts, d=None):
    k = sum(parts)
    d = d or 1 + 2 * 3 ** (k - 2)
    assert (d - 1) % (2 * 3 ** (k - 2)) == 0
    n = (k - len(parts)) * d + len(parts)
    holes = []
    v = 0
    for m in parts:
        holes.append([v + i * d for i in range(m)])
        v = holes[-1][-1] + 1
    assert v == n
    missing = {h for block in holes for h in block}
    endpoints = set()
    first = None
    data = []
    for choices in product(*(range(m) for m in parts)):
        ends = []
        taps = {}
        for positions, j in zip(holes, choices, strict=True):
            ends.extend(h + (d - 1) * int(i < j) for i, h in enumerate(positions))
            for i, h in enumerate(positions[1:], 1):
                taps[h - 1] = 0 if j < i else n - d + 1 if i == j else n
        y = residue(ends) * pow(2**n, -1, 3**k) % 3**k
        endpoints.add(y)
        g, r = profile(n, ends)
        if first is None:
            first = g, r
        assert all(
            g[t] == first[0][t] and r[t] == first[1][t]
            for t in range(n)
            if t not in missing
        )
        assert all(
            taps.get(t, 0) == (n - g[t] + g[(t + 1) % n] if t in ends else 0)
            for t in range(n)
            if t not in missing
        )
        path = trail(n, ends, y)
        data.append([choices, ends, list(taps.values()), path[0]])
    assert len(endpoints) == 1
    return {
        "holes": holes,
        "n": n,
        "sizes": parts,
        "d": d,
        "end": y,
        "candidates": data,
    }


def run(times, inputs):
    assert len(get("offsetloss", inputs)["tasks"]) == 10
    counts = [(3, 2), (3, 1, 1), (2, 2, 1), (2, 1, 1, 1)]
    tests = [finite(n) for n in range(6, 11)]
    assert tests[0]["max"][2] == 6 and tests[1]["max"][0] == 8
    return {
        "shapes": [[c, upper(c)] for c in counts],
        "calendars": tests,
        "positive": bundle([3, 2]),
    }
