"""Backward incompatibility and forward saturation of static packets."""

from itertools import combinations
from functools import cache
from random import Random
from ..thirtythree.fold import ok, initial, replay, BITS
from .common import past, get


@cache
def compatible(x, y, first, J):
    # On a common future word these two arrivals cannot be separated
    # by any static transition. Reject if a forced descendant disagrees.
    a, i = first
    b, j = J
    if not ok(tuple(sorted({a, b}))):
        return False
    if 4 in [i, j]:
        return True
    letters = ([x], [y], BITS, BITS)
    return all(
        compatible(x, y, (a | t, i + 1), (b | t, j + 1))
        for t in set(letters[i]) & set(letters[j])
    )


def try_order(x, y, spare, seed):
    rng = Random(seed)
    groups = initial(x, y) + [[] for _ in range(spare)]
    ids = {v: j for j, g in enumerate(groups) for v in g}
    history = [set((v, 0) for v in g) for g in groups]
    table = {}
    states = {i: set(g) for i, g in enumerate(groups) if g}
    for k, letters in enumerate(([x], [y], BITS, BITS)):
        packets = [
            ((i, b), {v | b for v in g}) for i, g in states.items() for b in letters
        ]
        rng.shuffle(packets)
        nxt = {}
        for edge, p in sorted(packets, key=lambda t: (t[0] not in table, -len(t[1]))):
            direct = sorted({ids[v] for v in p})
            rng.shuffle(direct)
            targets = (
                [table[edge]]
                if edge in table
                else direct + [j for j in range(len(groups)) if j not in direct]
            )
            for j in targets:
                g = history[j]
                if not all(
                    compatible(x, y, (a, k + 1), t) for a in p for t in sorted(g)
                ):
                    continue
                if not ok(tuple(sorted({v for v, _ in g} | p))):
                    continue
                table[edge] = j
                nxt.setdefault(j, set()).update(p)
                history[j].update((v, k + 1) for v in p)
                break
            else:
                return [k, edge, sorted(p), table.get(edge)]
        states = nxt
    go = [[table.get((i, b), 0) for b in BITS] for i in range(len(groups))]
    assert replay(x, y, groups, go) == [sorted({v for v, k in g}) for g in history]
    return dict(width=len(groups), groups=groups, go=go)


def triple(panel, split=None):
    nodes = {}
    for _, y, n, g, h, _ in panel:
        gs = list(map(tuple, g))
        step = list(h)
        if split and split[0] == y:
            j = split[1]
            gs.append(gs[j][1:])
            gs[j] = gs[j][:1]
            step.append(step[j])
        for j, q in enumerate(gs):
            nodes[y, j] = (q, [(y, t) for t in step[j]])
    classes = dict.fromkeys(nodes, 0)
    while True:
        labels = {}
        nxt = {
            k: labels.setdefault((q, tuple(classes[j] for j in h)), len(labels))
            for k, (q, h) in nodes.items()
        }
        if nxt == classes:
            break
        classes = nxt
    # A split can create two equivalent singleton nodes inside one arm.
    # Replay every start through the common matrix by mapping its owner.
    go = [None] * len(labels)
    for k, (g, h) in nodes.items():
        v = [classes[t] for t in h]
        assert go[classes[k]] in (None, v)
        go[classes[k]] = v
    return len(go), classes, go


def run(times, inputs):
    panel = past(32, "fold")["literal"]
    triples = []
    for arm in combinations(panel, 3):
        n, cl, h = triple(arm)
        triples.append([list(t[1] for t in arm), n])
    best = min(triples, key=lambda t: t[1])
    arms = [r for r in panel if r[1] in best[0]]
    opts = []
    for _, y, n, g, *_ in arms:
        for i, v in enumerate(g):
            if len(v) > 1:
                opts.append([triple(arms, (y, i))[0], y, i])
    count, y, i = min(opts)
    _, classes, go = triple(arms, (y, i))
    for _, t, n, g, h, _ in arms:
        ids = {v: j for j, a in enumerate(g) for v in a}
        starts = [
            classes[t, n if y == t and ids[v] == i and v != g[i][0] else ids[v]]
            for v in range(512)
        ]
        assert all(
            go[j] == [classes[t, b] for b in h[ids[v]]] for v, j in enumerate(starts)
        )
    solved = []
    for x, y, n, rows in get("fold")["orders"]:
        if "width" in rows[-1][-1]:
            continue
        for spare in (0, 1):
            trials = []
            for seed in range(12):
                z = try_order(x, y, spare, seed)
                trials.append(z)
                if isinstance(z, dict):
                    break
            solved.append([x, y, spare, trials])
            if isinstance(z, dict):
                break
    return dict(triples=triples, split=min(opts), count=len(opts), orders=solved)
