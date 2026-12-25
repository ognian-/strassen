"""Verify the frozen repair with integers before scoring on held tree edits."""

import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from ._topology import BANK, FOREST, LEAVES, MASK, edited, families, profile


def nni(T):
    V = T | set(LEAVES)
    for x in sorted(T):
        if x == MASK:
            continue
        y = min((y for y in T if x != y and x & y == x), key=int.bit_count)
        kids = sorted(v for v in V if v != x and v & x == v and x ^ v in V)
        assert len(kids) == 2
        for t in kids:
            z = t | (x ^ y)
            yield (x, y, z), T - {x} | {z}


def regraft(T):
    # Prune a single leaf, suppress its old parent and graft above
    # every (leaf or internal) clade, including the root.
    for a in LEAVES:
        base = {v & ~a for v in T}
        base = {v for v in base if v.bit_count() > 1}
        assert len(base) == len(LEAVES) - 2
        for w in sorted(base | (set(LEAVES) - {a})):
            H = frozenset(
                {w | a} | {v | a if w != v and v & w == w else v for v in base}
            )
            assert len(H) == len(T) and MASK in H
            yield (a, w), H


def direct(T, bank):
    def bit(v):
        if isinstance(v, int):
            return v in T
        a, b, c = v
        return any(a & t and b & t and not c & t for t in T)

    return sum(int(bit(q)) << i for i, q in enumerate(bank))


def holdout(f, bank, known):
    scores = {}
    records = Counter()
    first = {}
    m = (1 << len(BANK)) - 1
    base = [direct(T, bank) for T in FOREST]
    for i, T in enumerate(FOREST):
        for edit, U in f(T):
            if U in FOREST:
                records["excluded"] += 1
                continue
            if U in scores:
                records["repeated"] += 1
            if U in known:
                records["training_tree"] += 1
            if U not in scores:
                scores[U] = direct(U, bank)
            L = base[:]
            L[i] = scores[U]
            K = [x ^ y for x, y in combinations(L, 2)]
            d = min((x & m).bit_count() for x in K)
            s = min(x.bit_count() for x in K)
            records[d, s] += 1
            key = (d, s)
            first.setdefault(key, [i, *edit])
    independent = Counter()
    for i, T in enumerate(FOREST):
        for edit, U in f(T):
            if U in known or U in FOREST:
                continue
            L = base[:]
            L[i] = scores[U]
            independent[min((a ^ b).bit_count() for a, b in combinations(L, 2))] += 1
    known.update(scores)
    return [
        sorted((k, n) for k, n in records.items() if isinstance(k, str)),
        sorted([k, n, first[k]] for k, n in records.items() if not isinstance(k, str)),
        independent,
    ]


def run(times, inputs):
    import numpy as np

    fixed = json.loads(Path(__file__).with_name("_treefit.json").read_text())
    bank = [tuple(v) for v in fixed["repair"]]
    assert len(set(BANK + bank)) == len(BANK) + 6
    D, n, m, feat, row, _S = families()
    # Do not rerun or trust the optimizer. Sum integer prices on all
    # physically available distinct clades and rooted triples.
    load = np.zeros(n + m, dtype=np.int32)
    demand = 0
    for (E, j, k), weight in fixed["dual"]:
        assert weight > 0
        demand += weight * k
        load += weight * row(D.index((tuple(E), j, k)))
    assert demand > 5 * int(load.max())
    collisions = [(i, E, j) for i, (E, j, d) in enumerate(D) if d == 3]
    V = np.logical_and.reduce([row(i) for i, _, _ in collisions])
    clades = [feat(i) for i in np.flatnonzero(V[:n])]
    hist = Counter()
    for i, (E, j, k) in enumerate(D):
        diff = (profile(E, bank) ^ profile((j, 0, 0), bank)).bit_count()
        assert diff >= k
        hist[3 - k, 3 - k + diff] += 1
    known = {
        edited((i, a, b))
        for i in range(len(FOREST))
        for a, b in combinations(LEAVES, 2)
    }
    known.difference_update(FOREST)
    # First holdout is the same NNI challenge as LII, scored on the frozen
    # repair. Separate repeated trees again before the regraft comparison.
    records = [holdout(f, BANK + bank, known) for f in (nni, regraft)]
    return {
        "training": sorted(hist.items()),
        "collisions": [t[1:] for t in collisions],
        "common": clades,
        "commonTriple": int(V[n:].sum()),
        "prices": [demand, int(load[:n].max()), int(load[n:].max())],
        "sizes": [n, m],
        "fit": fixed,
        "held": records,
    }
