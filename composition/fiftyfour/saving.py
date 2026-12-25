"""Minimum checkpoint setup for shared and branch-specific requests."""

from itertools import product

from .incoming import boundary, incoming


def tree(root, n=12):
    nodes = [(root, 0)]
    parent = [None]
    child = [[]]
    names = {(root, 0, n): 0}

    def add(a, p, u, k):
        j = len(nodes)
        nodes.append((a, p))
        parent.append(u)
        child.append([])
        child[u].append(j)
        names[a, p, k] = j
        return j

    def grow(u, w):
        if not w:
            return
        a, _ = nodes[u]
        v = add(2 * a, 0, u, w - 1)
        grow(v, w - 1)
        if a % 3 == 2:
            h = add(2 * a, 1, u, w)
            j = add((2 * a - 1) // 3, 0, h, w - 1)
            grow(j, w - 1)

    grow(0, n)
    assert len(names) == len(nodes)
    chains = []
    for x in incoming(root, n)[0]:
        a = names[x, 0, 0]
        ids = []
        while a is not None:
            ids.append(a)
            a = parent[a]
        path, index, _, _ = boundary(x, n)
        assert [nodes[j] for j in ids] == [
            (x, int(t not in index)) for t, x in enumerate(path)
        ]
        chains.append(ids)
    assert set().union(*map(set, chains)) == set(range(len(nodes)))
    return nodes, parent, child, chains


def service(T, b, marked, local):
    nodes, _, child, chains = T
    tag = (len(nodes) - 1).bit_length()
    best = [None] * len(nodes)
    for i in reversed(range(len(nodes))):
        x, phase = nodes[i]
        choices = {}

        def post(age, price, plan, choices=choices):
            if age <= b:
                row = price, plan
                if age not in choices or row < choices[age]:
                    choices[age] = row

        for parts in product(*(best[j].items() for j in child[i])):
            times = [
                a + nodes[j][0].bit_length()
                for j, (a, _) in zip(child[i], parts, strict=True)
            ]
            pay = sum(z[0] for _, z in parts)
            selected = sum((z[1] for _, z in parts), ())
            if not (marked and phase):
                post(0, pay + tag + x.bit_length() + (not marked), (i,) + selected)
            if times:
                post((max if local else min)(times), pay, selected)
        best[i] = choices
    if not best[0]:
        return None
    price, selected = min(best[0].values())
    seen = set(selected)
    assert len(selected) == len(seen)
    assert price == sum(tag + nodes[i][0].bit_length() + (not marked) for i in selected)
    replay = {}
    for ids in chains:
        age = None
        for i in ids:
            if i in seen:
                age = 0
            assert age is not None
            replay[i] = (max if local else min)(replay.get(i, age), age)
            age += nodes[i][0].bit_length()
    assert max(replay.values()) <= b
    return [price, max(replay.values()), list(selected)]


def run(times, inputs):
    logs = []
    for root in range(1, 33):
        T = tree(root)
        panels = []
        for b in (8, 16, 32, 64):
            rows = [service(T, b, c, l) for c in (False, True) for l in (False, True)]
            for shared, local in (rows[:2], rows[2:]):
                if local is not None:
                    assert shared[0] <= local[0]
            panels.append([b, rows])
        logs.append([root, len(T[0]), panels])
    return logs
