"""Causal readiness monitors with physical address and update costs."""

from collections import Counter
from itertools import combinations

from ._prefixcode import analyze
from ._readiness import Gates
from .common import old


def charge(g, k, H):
    # Automatic hardware latches. If a transition (old bit, label)
    # is ambiguous globally, re-read this particular gate. Count both
    # bits changed and addresses used during the incoming history.
    transitions = g.update((k,))
    counts = Counter()
    for s, path, j in H:
        x = g.seed[s]
        u = g.bit(x, k)
        reads = changes = 0
        for i in path:
            values = transitions[u << k, i]
            x ^= 1 << i
            if len(values) > 1:
                reads += 1
                v = g.bit(x, k)
            else:
                v = next(iter(values)) >> k
            assert v == g.bit(x, k)
            changes += int(v != u)
            u = v
        counts[reads, changes] += 1
    return sorted(counts.items())


def masks(g):
    reach = []
    for B, row in zip(g.blocks, old("eml"), strict=True):
        assert tuple(row[4][:2]) == g.bill((B,))
        allcuts = [(g.bill(g.split(B, k)), k) for k in range(1, 64)]
        price = min(a for a, k in allcuts)
        assert price == tuple(row[5][:2])
        reach.append([k for a, k in allcuts if a == price])
    return reach


def functions(g, Q, W):
    # Check every legal bit on both blocks simultaneously. Identical
    # tuples of raw readiness values must give identical outputs.
    trials = []
    for B, opts in zip(g.blocks, W, strict=True):
        proposals = []
        for a in opts:
            code = {}
            for j, x in enumerate(B):
                bit = (a >> j) & 1
                v = g.ready[x] & Q
                if code.setdefault(v, bit) != bit:
                    break
            else:
                proposals.append((a, code))
        trials.append(proposals)
    joint = None
    for a, L in trials[0]:
        for b, R in trials[1]:
            for flip in range(2):
                if all(L[x] == R[x] ^ flip for x in set(L) & R.keys()):
                    d = {**L, **{x: k ^ flip for x, k in R.items()}}
                    joint = [a, b ^ (-flip & 127), sorted(d.items())]
                    break
            if joint:
                break
        if joint:
            break
    return [v[0][0] if v else None for v in trials] + [joint]


def study(g):
    W = masks(g)
    single = []
    for i in g.ports:
        table = g.update((i,))
        bad = [(k, sorted(v.items())) for k, v in sorted(table.items()) if len(v) > 1]
        change = [
            (x >> i, k, next(iter(v)) >> i)
            for (x, k), v in sorted(table.items())
            if len(v) == 1 and next(iter(v)) != x
        ]
        row = []
        for B, H in zip(g.blocks, g.histories, strict=True):
            info = g.partition(B, (i,))
            d, n = g.bill(info)
            row.append([g.mask(B, i), d, n, charge(g, i, H)])
        single.append([i, len(table), bad, change, row])
    assert [r[0] for r in single if r[2]] == [38]
    for p in g.ports:
        assert all(g.bit(x, p) == (x >> p & 1 and not x & g.ops[p]) for x in g.nodes)
    counts = Counter()
    best = {}
    opt = {}
    programs = {}
    unstable = Counter()
    for n in range(len(g.ports) + 1):
        for P in combinations(g.ports, n):
            # Monitors for the other nine ports update separately.
            valid = 38 not in P or all(len(s) == 1 for s in g.update(P).values())
            assert valid == (38 not in P or {23, 27} <= set(P))
            unstable[n, int(valid)] += 1
            L = sum(1 << p for p in P)
            cost = []
            for B in g.blocks:
                d, a = g.bill(g.partition(B, P))
                cost.append((d, a))
            joint = max(x[0] for x in cost), sum(x[1] for x in cost)
            key = tuple(cost)
            counts[n, int(valid), key] += 1
            if valid:
                for j, q in enumerate((*cost, joint)):
                    z = best.setdefault((j, n), (q, [], 0))
                    if q < z[0]:
                        z = q, [], 0
                    if q == z[0]:
                        best[j, n] = q, z[1] or list(P), z[2] + 1
            if n <= 5:
                for k, r in enumerate(functions(g, L, W)):
                    if r is not None:
                        for strict in range(1 + valid):
                            code = (n, P, r)
                            opt[k, strict] = min(opt.get((k, strict), code), code)
        if n == 5:
            assert len(opt) == 6
    for i in (0, 1):
        for n in (0, 1):
            P = best[i, n][1]
            programs[str(2 * i + n)] = g.bill(g.partition(g.blocks[i], P), True)
    three = analyze(g, W)
    # Reveal every mandatory ancestor at each checkpoint. The full
    # price includes a fresh address for each query through the tree.
    assert g.width == 7
    return {
        "size": [len(g.nodes), len(g.edges), g.sizes],
        "ports": g.ports,
        "single": single,
        "split": W,
        "monitors": sorted(unstable.items()),
        "profiles": sorted(counts.items()),
        "best": sorted(best.items()),
        "programs": programs,
        "combine": sorted(opt.items()),
        "register": three,
        "histories": g.histories,
    }


def run(times, inputs):
    return study(Gates())
