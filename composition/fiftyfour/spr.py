"""Cohort of named regrafts and the exact options for one replacement."""

from collections import Counter
from itertools import combinations
from struct import pack
from time import perf_counter

import numpy as np

from ..fiftythree._topology import BANK, FOREST, LEAVES, MASK
from ..fiftythree.jointtrees import certify, swaps
from ..fiftythree.topology import direct, nni, regraft
from .common import old


def branch(T, cherry=True):
    """Prune an internal clade as a unit. Include the root edge on return."""
    for a in sorted(T):
        if a == MASK or (a.bit_count() == 2) != cherry:
            continue
        part = {v for v in T if v & a == v}
        base = {v & ~a for v in T}
        base = {v for v in base if v.bit_count() > 1}
        targets = sorted(base | {b for b in LEAVES if not a & b})
        assert len(targets) == 2 * (len(LEAVES) - a.bit_count()) - 1
        for w in targets:
            tree = frozenset(
                part | {w | a} | {v | a if w != v and v & w == w else v for v in base}
            )
            assert MASK in tree and len(T) == len(tree)
            yield (a, w), tree


def gram(T):
    Z = np.array([[bool(a & t) for t in T] for a in LEAVES], np.int16)
    return Z @ Z.T


def supply(tests, bank, choices, refs):
    """All available clades and triples must answer every active question."""
    if any(d > 1 for h, j, d in tests):
        return [0, 0, []]
    assert tests
    possible = (tests[0][0] ^ FOREST[tests[0][1]]) - set(bank)
    abc = choices
    for H, j, d in tests:
        possible &= H ^ FOREST[j]
        if len(abc):
            G = gram(H)
            R = refs[j]
            a, b, c = abc.T
            abc = abc[(G[a, b] > G[a, c]) ^ (R[a, b] > R[a, c])]
        elif not possible:
            break
    return [
        len(possible),
        len(abc),
        [min(possible)]
        if possible
        else [[LEAVES[u].bit_length() - 1 for u in abc[0]]]
        if len(abc)
        else [],
    ]


def options(tests, bank, refs, choices):
    # First require every pre-existing miss. Deleting an additional
    # satisfied answer can create an extra deficit in the same comparison.
    misses = [r for r in tests if r[-1] < 3]
    assert misses
    need = [(H, j, 3 - d) for H, j, v, d in misses]
    out = [supply(need, bank, choices, refs)]
    for bit in range(26, 33):
        demands = [(H, j, 3 + (v >> bit & 1) - d) for H, j, v, d in misses]
        demands.extend((H, j, 1) for H, j, v, d in tests if d == 3 and v >> bit & 1)
        out.append(supply(demands, bank, choices, refs))
    return out


def run(times, inputs):
    z = old("jointtrees")["certificate"]
    bank = BANK + [tuple(q) if isinstance(q, list) else q for q in z["bank"]]
    assert len(set(bank)) == 33
    other = [(1 << 3, 1 << 7, 1 << 96), (1 << 3, 1 << 60, 1 << 7), (1 << 9) | (1 << 57)]
    issued = bank + other
    assert len(set(issued)) == 36
    main = (1 << len(bank)) - 1
    short = main ^ (1 << 29)
    panels = (main, short | 1 << 33, short | 1 << 34, main | 1 << 35)
    ref = [direct(T, issued) for T in FOREST]
    for x, y in combinations(ref, 2):
        assert min(((x ^ y) & p).bit_count() for p in panels) >= 3
    prices = certify(z["dual"])
    assert prices == [37, 6, 6]
    refs = [gram(T) for T in FOREST]
    triples = np.array(
        [
            (i, j, k)
            for i, j in combinations(range(len(LEAVES)), 2)
            for k in range(len(LEAVES))
            if k not in (i, j) and (LEAVES[i], LEAVES[j], LEAVES[k]) not in bank
        ],
        np.int16,
    )
    indices = {}
    known = {}
    cases = []
    tests = []
    history = set()
    for k, f in enumerate((swaps, nni, regraft, branch, lambda T: branch(T, False))):
        begin = perf_counter()
        by = {}
        counts = Counter()
        oldtypes = Counter()
        distance = Counter()
        fresh = Counter()
        sample = {}
        cuts = Counter()
        intersection = Counter()
        for i, T in enumerate(FOREST):
            for e, H in f(T):
                counts["attempts"] += 1
                if H in FOREST:
                    counts["self" if H == T else "another_reference"] += 1
                    continue
                # Fixed-width collision-free encoding of the complete topology.
                key = pack(
                    "!94I", *sorted(indices.setdefault(v, len(indices)) for v in H)
                )
                if key in by:
                    counts["duplicate"] += 1
                    if i != by[key]:
                        counts["new_origin"] += 1
                    else:
                        continue
                by[key] = i
                seen = known.get(key, 0)
                if seen:
                    intersection[seen] += 1
                    for a in range(k):
                        if seen >> a & 1:
                            oldtypes[a] += 1
                u = direct(H, issued)
                differences = [(j, u ^ r) for j, r in enumerate(ref) if j != i]
                ds = tuple(
                    min((v & p).bit_count() for j, v in differences) for p in panels
                )
                assert ds[2] >= 3 and ds[3] >= 3
                if k < 4:
                    assert ds[1] >= 3
                if k < 3:
                    assert ds[0] >= 3
                distance[ds] += 1
                if not seen:
                    fresh[ds] += 1
                for j, v in differences:
                    value = v & main
                    d = value.bit_count()
                    if d < 3:
                        assert not seen and d == 2 and k >= 3
                        cuts[i, j, e[0]] += 1
                        sample.setdefault("failure", [i, e, j, value])
                    if d <= 3 and (d < 3 or value >> 26):
                        history.add((i, j))
                        tests.append((H, j, value, d))
        assert not counts["new_origin"]
        known.update({s: known.get(s, 0) | 1 << k for s in by})
        result = {
            "moves": dict(counts),
            "topologies": len(by),
            "new": sum(fresh.values()),
            "overlap": sorted(intersection.items()),
            "earlier": sorted(oldtypes.items()),
            "all": sorted(distance.items()),
            "fresh": sorted(fresh.items()),
            "cuts": sorted(cuts.items()),
            "sample": sample,
        }
        times[str(k)] = perf_counter() - begin
        if k >= 3:
            begin = perf_counter()
            result["options"] = options(tests, bank, refs, triples)
            times["repair" + str(k)] = perf_counter() - begin
        cases.append(result)
    return {
        "lower": prices,
        "bank": bank,
        "probes": other,
        "universe": len(known),
        "cases": cases,
        "types": len(history),
        "marks": len(indices),
    }
