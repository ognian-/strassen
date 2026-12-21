"""Orbit observations and a first test installed across price regimes."""

from collections import Counter
from itertools import combinations, product
from math import comb

from ..twentyeight import chiral
from ..twentynine.readings import p
from .common import earlier as old
from .common import old as previous


def optical():
    v = next(r["counts"] for r in old("jones")["results"] if r["counts"])
    letters = chiral.fibres.LETTERS
    assert len(v) == 639
    contexts = []
    for i, x in enumerate(v):
        for e, s in product(range(2), repeat=2):
            z = Counter()
            for a, b in zip(letters, x, strict=True):
                z[a % 256] += b
            z[8] += e
            contexts.append((s, tuple(z[k] for k in (0, 1, 2, 4, 8, 16, 32, 64, 128))))
    reduced = sorted(set(contexts))

    def evaluate(f):
        parity = [
            sum(f[j] for j in range(256) if j.bit_count() % 2 == s) for s in (0, 1)
        ]
        return tuple(
            abs(
                parity[s]
                + sum(u * f[j] for j, u in zip((0, 1, 2, 4, 8, 16, 32, 64, 128), x))
            )
            for s, x in reduced
        )

    def score(i, p):
        bits = [i >> ((j + p) % 8) & 1 for j in range(8)]
        return -sum(
            comb(bits[j + 1 :].count(0) + 6, 7) for j, b in enumerate(bits) if b
        )

    probes = {}

    def add(name, cost, f):
        q = evaluate(f)
        if q not in probes or cost < probes[q][0]:
            probes[q] = (cost, name)

    for j in range(8):
        add(f"mark{j}", 9, [score(i, j) for i in range(256)])
    add("cyclic8", 8, [int(i.bit_count() == 1) for i in range(256)])
    # On a single-bit addition only the projected nine entries matter.
    seen = set()
    for i, (tag, cost, f) in enumerate(chiral.readers()):
        if cost > 9:
            continue
        key = (
            cost,
            tuple(f[j] for j in (0, 1, 2, 4, 8, 16, 32, 64, 128)),
            sum(f),
            sum(f[j] for j in range(256) if j.bit_count() % 2),
        )
        if key in seen:
            continue
        seen.add(key)
        add(str(i), cost, f)
    qs = sorted(probes, key=lambda a: probes[a])
    n = len(reduced)
    actions = []
    edges = set()
    for i, a in enumerate(qs):
        blocks = {}
        for j, t in enumerate(a):
            blocks.setdefault(t, []).append(j)
        bad = [(k, g) for k, g in blocks.items() if len(g) > 1]
        decision = []
        live = set(range(i + 1, len(qs)))
        for k, g in sorted(bad, key=lambda pair: -len(pair[1])):

            def valid(j):
                return len({qs[j][x] for x in g}) == len(g)

            live = {j for j in live if valid(j)}
            choice = next((j for j in range(len(qs)) if valid(j)), None)
            if choice is None:
                break
            decision.append((k, choice))
        else:
            actions.append(
                (
                    probes[a][0]
                    + max([probes[qs[j]][0] for _, j in decision], default=0),
                    i,
                    decision,
                )
            )
            edges.update((i, j) for j in live)
    assert all(len(set(q)) < n for q in qs)
    # Distance three in four symbols is equivalent to all pairs separating.
    cliques = []
    for i, j in sorted(edges):
        for k in range(j + 1, len(qs)):
            if (i, k) in edges and (j, k) in edges:
                for t in range(k + 1, len(qs)):
                    if all((r, t) in edges for r in (i, j, k)):
                        cliques.append(
                            (sum(probes[qs[u]][0] for u in (i, j, k, t)), i, j, k, t)
                        )
    # For five readings (including repeated probes), every triple must
    # distinguish all labels. Intersect the separating choices of a
    # third probe over the ambiguous pairs of labels in each fibre.
    small = [q for q in qs if probes[q][0] == 8]
    assert all(probes[q][0] in (8, 9) for q in qs)
    cheap = {}
    for i, row in enumerate(zip(*small)):
        if row in cheap:
            collision = [cheap[row], i]
            break
        cheap[row] = i
    else:
        raise AssertionError("all price-eight probes distinguish the labels")
    from functools import cache

    @cache
    def separates(i, j):
        return sum(1 << k for k, q in enumerate(qs) if q[i] != q[j])

    @cache
    def third(a, b):
        permitted = (1 << len(qs)) - 1
        groups = {}
        for j, t in enumerate(zip(qs[a], qs[b])):
            g = groups.setdefault(t, [])
            for i in g:
                permitted &= separates(i, j)
                if not permitted:
                    return 0
            g.append(j)
        return permitted

    sizes = Counter()

    def extend(word, mask):
        sizes[len(word)] += 1
        if len(word) == 5:
            return (sum(probes[qs[i]][0] for i in word), *word)
        best = (99,)
        while mask:
            x = mask & -mask
            j = x.bit_length() - 1
            keep = mask
            for i in word:
                keep &= third(i, j)
            if keep or len(word) == 4:
                best = min(best, extend(word + (j,), keep))
            mask -= x
        return best

    # A complete five-word solution also needs the triples ending
    # at the fifth position. These were checked in its parent's mask.
    five = extend((), (1 << len(qs)) - 1)
    pair = min((probes[qs[i]][0] + probes[qs[j]][0], i, j) for i, j in edges)
    safe = min(cliques + [five, (3 * pair[0], *pair[1:] * 3)])
    assert all(
        len(set(zip(*(qs[j] for j in g)))) == n
        for g in combinations(safe[1:], len(safe) - 3)
    )
    return dict(
        menu=list(map(probes.get, qs)),
        conditional=min(actions),
        fixed=pair,
        edges=sorted(edges),
        safe=safe,
        four=len(cliques),
        five=[five, sorted(sizes.items())],
        cheap_collision=collision,
        labels=n,
    )


def phase():
    clocks, *_ = p.source()
    results = []
    for fee, masks, overlap, regimes in previous("optics")["phase"]:
        maximum = []
        for i in range(14):
            regret = [
                tuple(a - b for a, b in zip(values[i], opt, strict=True))
                for seg, opt, idx, values in regimes
            ]
            maximum.append(p.old.maximum(regret, clocks)["polynomial"])
        best = p.old.maximum(maximum, clocks, -1)
        assert bool(overlap) == (not any(best["polynomial"]))
        results.append([fee, masks, best, maximum])
    return results


def run(times, inputs):
    return dict(optical=optical(), phase=phase())
