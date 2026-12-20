"""Whole-state compatibility under a bounded number of common positive edits."""

from collections import Counter
from functools import reduce
from itertools import product
from operator import and_

from ..twentythree.fold import analyze
from .common import get

BITS = [1 << i for i in range(9)]


def intersections(keys, opts):
    return [reduce(and_, (r[x] for x in keys)) for r in opts]


def distance(opts):
    # Strictly increasing insertions in the Boolean product can be processed backwards.
    dp = {}
    counts = Counter()
    examples = {}
    for x in reversed(range(512)):
        for y in reversed(range(x + 1, 512)):
            i = next((i for i, r in enumerate(opts) if not r[x] & r[y]), None)
            best = (0, 0, i) if i is not None else (10, 0, -1)
            if i is None:
                for u in BITS:
                    a, b = sorted([x | u, y | u])
                    if a == b or (a, b) == (x, y):
                        continue
                    d, z, h = dp[a, b]
                    best = min(best, (d + 1, z | u, h))
            dp[x, y] = best
            d, z, h = best
            if d < 10:
                assert d == z.bit_count() and not opts[h][x | z] & opts[h][y | z]
            counts[d] += 1
            examples.setdefault(d, [x, y, z, h])
    return counts, examples


def partition(opts):
    # First-fit initial groups, without any pairwise shortcut.
    live = []
    for x in range(512):
        for keys, v in live:
            a = [t & r[x] for t, r in zip(v, opts)]
            if all(a):
                keys.append(x)
                v[:] = a
                break
        else:
            live.append(([x], [r[x] for r in opts]))
    return [v[0] for v in live]


def follow(opts, items):
    # The key includes the initial group and the common insertion mask.
    # This stores every legal transition, with a precise failure horizon.
    hist = Counter()
    failure = Counter()
    examples = {}
    rows = []
    transitions = []
    for ids in items:
        depth = 10
        # Test all insertions, including histories that have previously lost
        # a common answer. Bit z records feasibility at cumulative edit z.
        sets = [frozenset(x | z for x in ids) for z in range(512)]
        valid = sum(
            1 << z for z, keys in enumerate(sets) if all(intersections(keys, opts))
        )
        edges = Counter()
        for z, keys in enumerate(sets):
            for bit in BITS:
                target = z | bit
                assert {x | bit for x in keys} == sets[target]
                edges[2 * (valid >> z & 1) + (valid >> target & 1)] += 1
        transitions.append([valid, edges])
        for z in sorted(range(512), key=int.bit_count):
            if z.bit_count() > depth:
                break
            keys = sorted(sets[z])
            answer = intersections(keys, opts)
            if all(answer):
                hist[len(keys)] += 1
                continue
            depth = z.bit_count()
            h = answer.index(0)
            core = keys.copy()
            for x in keys:
                if not reduce(and_, (opts[h][y] for y in core if y != x), -1):
                    core.remove(x)
            failure[len(core)] += 1
            examples.setdefault(len(core), [ids, z, h, core])
        rows.append([ids, depth])
        assert depth == min(
            (z.bit_count() for z in range(512) if not valid >> z & 1), default=10
        )
    return dict(
        groups=rows,
        transitions=transitions,
        depth=Counter(r[-1] for r in rows),
        tested=hist,
        failed=failure,
        examples=examples,
    )


def run(times, inputs):
    panel = get("dispatch", inputs)
    out = {}
    for k, options in [
        ("complete", panel["cells"]),
        ("partial", [x[2] for x in panel["global_groups"]]),
    ]:
        counts, ex = distance(options)
        out[k] = dict(
            pairs=counts, witness=ex, states=follow(options, partition(options))
        )
    totals = Counter()
    for r in product(range(1, 8), repeat=4):
        z = analyze([r])
        if z["joint_obstruction"]:
            assert not reduce(and_, r) and all(x & y for x, y in product(r, r))
            totals["joint"] += 1
    assert totals["joint"] == 60
    out["previous"] = totals
    return out
