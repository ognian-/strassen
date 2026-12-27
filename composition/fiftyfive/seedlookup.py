"""One lasting seed or one code per mask on the fourth readiness date."""

from collections import Counter, defaultdict

from ..fiftyfour._lights import Lights
from ._seedproof import chain_proof, obstruction, swap
from ._seedwords import EXTRA, MASK, SEED, SINK


def panel():
    g = Lights()
    g.H.append([(s, (*w, j), y) for s, w, x in g.H[-1] for j, y in g.next[x].items()])
    names = dict(
        zip(
            sorted({i for _, w, _ in g.H[4] for i in w}), "abcdefghijklmno", strict=True
        )
    )

    def word(b, x):
        return "".join(a for i, a in names.items() if ((b ^ x) >> i) & 1)

    assert [word(g.base, x) for x in g.seed] == ["c", "a"]

    def data(seed=None):
        levels = []
        edges = defaultdict(set)
        actual = {}
        b = g.seed[seed] if seed is not None else g.base
        for h in g.H:
            group = set()
            for s, w, x in h:
                if seed is not None and seed != s:
                    continue
                a = word(b, x)
                assert actual.setdefault(a, x) == x
                group.add(a)
                if w:
                    i = w[-1]
                    edges[a].add((word(b, x ^ (1 << i)), names[i]))
            levels.append(sorted(group))
        return (levels, {x: sorted(B) for x, B in sorted(edges.items())}), actual

    branch, left = data(0)
    other, right = data(1)
    joint, global_masks = data()
    assert [[*sorted(map(swap, h))] for h in branch[0]] == other[0]
    assert {
        swap(x): sorted((swap(p), swap(j)) for p, j in B) for x, B in branch[1].items()
    } == other[1]
    return g, branch, joint, left, right, global_masks


def colors(levels, mapping, rows):
    return {
        mapping[x]: c
        for B, V in zip(levels, rows, strict=True)
        for x, c in zip(B, V, strict=True)
    }


def words(branch, joint, left, right, global_masks):
    first = colors(branch[0], left, SEED)
    route = {(0, x): c for x, c in first.items()}
    for a, x in left.items():
        c = first[x]
        other = (c & 63) | ((c & 64) << 1) | ((c & 128) >> 1)
        route[1, right[swap(a)]] = 255 ^ other
    return route, colors(joint[0], global_masks, MASK)


def states(g, persist):
    paths = {}
    for s, seed in enumerate(g.seed):
        reached = {seed}
        for x in sorted(g.nodes, key=int.bit_count, reverse=True):
            if x not in reached:
                continue
            reached.update(g.next[x].values())
            if persist:
                paths[s, x] = {i: (s, y) for i, y in g.next[x].items()}
            else:
                paths[x] = g.next[x].copy()
    return paths


def complete(g, persist, assigned, width):
    """Least deterministic identification, then the supplied compression."""
    edges = states(g, persist)
    rep = {x: x for x in edges}
    parts = {x: [x] for x in edges}
    roots = {}
    colors = assigned.copy()
    todo = [(roots.setdefault(c, x), x) for x, c in assigned.items()]
    while todo:
        x, y = todo.pop()
        a, b = rep[x], rep[y]
        if a == b:
            continue
        assert a not in colors or b not in colors or colors[a] == colors[b]
        if len(parts[a]) < len(parts[b]):
            a, b = b, a
        for t in parts[b]:
            rep[t] = a
        parts[a].extend(parts.pop(b))
        if b in colors:
            colors[a] = colors.pop(b)
        for j, z in edges.pop(b).items():
            if j in edges[a]:
                todo.append((edges[a][j], z))
            else:
                edges[a][j] = z
    active = set(colors)
    while more := {
        x
        for x, U in edges.items()
        if x not in active and any(rep[y] in active for y in U.values())
    }:
        active.update(more)
    residual = sorted(active - colors.keys(), key=lambda x: min(parts[x]))
    if persist and width == 8:
        extra = EXTRA[0]
        sink = SINK
    else:
        choices = iter(sorted(set(range(1 << width)) - set(colors.values())))
        extra = [next(choices) for _ in residual]
        sink = next(choices)
    colors.update(zip(residual, extra, strict=True))
    label = {x: colors.get(rep[x], sink) for x in rep}
    assert all(assigned[x] == label[x] for x in assigned)
    assert all(0 <= c < 1 << width for c in label.values())
    table = {}
    visits = 0
    for x, U in states(g, persist).items():
        for j, y in U.items():
            assert table.setdefault((label[x], j), label[y]) == label[y]
            visits += 1
    return table, [
        len(rep),
        visits,
        len(parts),
        len(roots),
        len(active),
        len(set(label.values())),
    ]


def replay(g, persist, assigned, width):
    key = (lambda s, x: (s, x)) if persist else (lambda s, x: x)
    table, graph = complete(g, persist, assigned, width)
    start = [assigned[key(s, x)] for s, x in enumerate(g.seed)]
    assert start[0] != start[1]
    costs = []
    for h in g.H:
        readings = {}
        by_mask = defaultdict(set)
        count = Counter()
        for s, w, x in h:
            c = start[s]
            bill = 0
            for j in w:
                b = table[c, j]
                bill += (b ^ c).bit_count()
                c = b
            assert c == assigned[key(s, x)] and readings.setdefault(c, x) == x
            by_mask[x].add(c)
            count[bill] += 1
            g.trace(x, ("run", g.resume(x)))
        costs.append(
            {
                "histories": len(h),
                "masks": len(by_mask),
                "outputs": len(readings),
                "two_codes": sum(len(B) == 2 for B in by_mask.values()),
                "peak": max(count),
                "total": sum(c * n for c, n in count.items()),
                "histogram": sorted(count.items()),
            }
        )
    assert all(c["peak"] == d for d, c in enumerate(costs))
    return {
        "start": start,
        "width": width,
        "dates": costs,
        "total": sum(c["total"] for c in costs),
        "graph": graph,
        "table": sorted([*x, y] for x, y in table.items()),
    }


def run(times, inputs):
    g, branch, joint, *physical = panel()
    route, global_mask = words(branch, joint, *physical)
    chain_route, chain_mask = chain_words(*physical)
    support = [min(len(g.next[x]) for _, _, x in h) for h in g.H[:-1]]
    assert min(support) >= 2
    return {
        "least_choices": support,
        "cheapest": {
            "proof": chain_proof(branch, joint),
            "persistent": replay(g, True, chain_route, 10),
            "shared": replay(g, False, chain_mask, 12),
        },
        "persistent": replay(g, True, route, 8),
        "shared": replay(g, False, global_mask, 9),
        "excluded": obstruction(branch, joint),
    }


def chain_words(left, right, global_masks):
    letters = {j: 1 << i for i, j in enumerate("abdefgijko")}
    letters["l"] = letters["g"]
    route = {}
    for word, x in left.items():
        value = sum(letters.get(j, 0) for j in word)
        assert not {"l", "g"} <= set(word)
        route[0, x] = value
        route[1, right[swap(word)]] = 1023 ^ value
    letters = {j: 1 << i for i, j in enumerate("abcdefgijklo")}
    shared = {
        x: sum(letters.get(j, 0) for j in word) for word, x in global_masks.items()
    }
    return route, shared
