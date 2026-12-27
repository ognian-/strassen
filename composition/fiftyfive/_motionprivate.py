"""Private-site certificates for all nine-step singleton-demand lower bounds."""

from collections import Counter, defaultdict
from itertools import combinations, product

from ..fiftyfour._walkmenus import ids, mask
from .motionlarger import saturated

ORIGIN = ((1, 28, 37), (10, 19, 46))


def lower(Q, cap, target, save=False):
    """Check the obstruction to one fewer message without a SAT solver."""
    H = {sum(x for x in q if x.bit_count() == 1) for q in Q} - {0}
    D = defaultdict(int)
    for h in H:
        for i in ids(h):
            D[i] |= h
    all_cells = mask(D)
    report = {
        "sites": len(D),
        "demands": len(H),
        "neighbors": sorted(Counter(x.bit_count() for x in D.values()).items()),
    }
    if target == 2:
        assert len(D) > cap
        return report
    if target == 3:
        assert len(D) == 2 * cap
        u = next(iter(D.values()))
        while u != all_cells:
            old = u
            for i in ids(u):
                u |= D[i]
            assert u != old
        report["connected"] = True
        return report
    assert target == 4
    slots = saturated(D, cap)
    pairs = {mask((i, j)) for i in D for j in ids(D[i])}
    sizes = Counter(s for s, _, _ in slots)
    required = 2 * len(D) - 3 * cap
    assert required > 2 * max(sizes)
    sets = Counter()
    failures = Counter()
    banks = []
    for U in combinations(slots, 3):
        if any((p & b) or (q & a) for (_, p, a), (_, q, b) in combinations(U, 2)):
            continue
        a, b, c = (A for _, _, A in U)
        priv = sum(p for _, p, _ in U)
        if priv.bit_count() < required + (a & b & c).bit_count():
            continue
        assert priv.bit_count() == required
        sets[tuple(sorted(t.bit_count() for t in (a, b, c)))] += 1
        # The price bound is tight on these survivors. Every nonprivate
        # site must occur twice. The missing occurrences have distinct sites.
        assert (a | b | c) == all_cells
        need = list(ids((a ^ b ^ c) ^ priv))
        assert len(need) == 3
        for places in product(range(3), repeat=3):
            menus = [a, b, c]
            for i, j in zip(need, places, strict=True):
                menus[j] |= 1 << (i - 1)
            if any(u.bit_count() != cap for u in menus):
                continue
            assert all(any(e & x == e for x in menus) for e in pairs)
            assert all(mask(triple) in H for triple in ORIGIN)
            missed = tuple(
                t for t in ORIGIN if not any(mask(t) & u == mask(t) for u in menus)
            )
            assert missed
            failures[missed] += 1
            if save:
                banks.append([list(ids(u)) for u in menus])
    report.update(
        private_sizes=sorted(sizes.items()),
        triples=sorted(sets.items()),
        failures=sorted(failures.items()),
    )
    if save:
        report["pair_completions"] = banks
    return report
