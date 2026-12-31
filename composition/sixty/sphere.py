"""Commit to an outer walk before the punctures are announced."""

import argparse
import json
import random
from collections import Counter
from functools import reduce
from itertools import combinations
from operator import xor
from pathlib import Path

from .glue import edge, fillings, population, rank


def sphere():
    a, e, f, t, _, _ = population(2)
    inner = tuple(i for i, row in enumerate(a) if len(row) == 14)
    assert inner == tuple(range(15))
    labels = fillings(e, t)
    out = set(range(15, len(a)))
    queue = [min(out)]
    paths = {queue[0]: 0}
    tree = set()
    for i in queue:
        for j in sorted(out & a[i]):
            if j not in paths:
                x = edge(i, j)
                tree.add(x)
                paths[j] = paths[i] ^ labels[x]
                queue.append(j)
    assert len(queue) == len(out)
    wires = [x for x in e if x[0] in out and x not in tree]
    cycles = [paths[i] ^ paths[j] ^ labels[i, j] for i, j in wires]
    faces = [sum(1 << j for j, t in enumerate(f) if u in t) for u in inner]
    return a, e, f, t, labels, tree, wires, cycles, faces


def signals(cycles, z):
    return [
        [
            sum(((v >> i) & 1) << k for k, v in enumerate(cycles))
            for i in range(231)
            if (s >> i) & 1
        ]
        for s in z
    ]


def reduced(rows):
    a = {}
    for x in rows:
        while x:
            t = x.bit_length() - 1
            if t not in a:
                a[t] = x
                break
            x ^= a[t]
    return a


def transform(basis, x):
    bits = 0
    while x:
        k = x.bit_length() - 1
        u, i = basis[k]
        x ^= u
        bits ^= i
    return bits


def order(plots):
    forward = {}
    counts = []
    for group in plots:
        for x in group:
            y = x
            while y and y.bit_length() - 1 in forward:
                y ^= forward[y.bit_length() - 1][0]
            if y:
                forward[y.bit_length() - 1] = (y, 1 << len(forward))
        counts.append(len(forward))
    assert len(forward) == 71
    matrices = [[transform(forward, x) for x in group] for group in plots]
    tests = [[] for i in forward]
    for i, j in combinations(range(15), 2):
        base = reduced(matrices[i] + matrices[j])
        for r, q in base.items():
            tests[r].append((i, j, q))
    return forward, counts, matrices, tests


def image(d, w):
    ans = 0
    while d:
        k = d.bit_length() - 1
        ans ^= w[k]
        d ^= 1 << k
    return ans


def reduceby(x, b):
    while x and x.bit_length() - 1 in b:
        x ^= b[x.bit_length() - 1]
    return x


def design(cycles, z):
    rng = random.Random(606)
    F, h, m, g = order(signals(cycles, z))
    base = {(i, j): reduced(m[i] + m[j]) for i, j in combinations(range(15), 2)}

    def extend(w):
        k = len(w)
        needs = []
        eq = {}
        for u, v, q in g[k]:
            offset = image(q ^ (1 << k), w)
            b = reduced(image(r, w) for j, r in base[u, v].items() if j < k)
            if len(b) == 15:
                normal = sum((1 << i) for i in range(16) if reduceby(1 << i, b))
                rhs = 1 ^ ((offset & normal).bit_count() % 2)
                while normal:
                    s = normal.bit_length() - 1
                    if s not in eq:
                        eq[s] = (normal, rhs)
                        break
                    a, d = eq[s]
                    normal ^= a
                    rhs ^= d
                if normal == 0 and rhs:
                    return
            else:
                needs.append((b, offset))
        needs.sort(key=lambda t: -len(t[0]))
        for _ in range(220):
            val = rng.randrange(65536)
            for s, (a, d) in sorted(eq.items()):
                val ^= (((a & val).bit_count() & 1) ^ d) << s
            if all(reduceby(val ^ off, b) for b, off in needs):
                return val

    w = [1 << i for i in range(8)]
    for end in h[1:]:
        for attempt in range(120):
            add = []
            while len(w) + len(add) < end:
                val = extend(w + add)
                if val is None:
                    break
                add.append(val)
            else:
                w += add
                assert attempt == 0
                break
        else:
            raise ValueError(end)
    assert len(w) == 71
    ans = [image(transform(F, 1 << i), w) for i in range(71)]
    return ans, h


def lift_walk(a, tree, wires, choices):
    # Fix odd multiplicities by postorder on the tree.
    live = sorted({i for e in wires + list(tree) for i in e})
    root = live[0]
    parent = {root: None}
    queue = [root]
    for v in queue:
        for i in sorted(a[v]):
            if i not in parent and edge(i, v) in tree:
                parent[i] = v
                queue.append(i)
    assert sorted(queue) == live
    selected = {x for x, w in zip(wires, choices, strict=True) if w}
    ends = Counter(i for e in selected for i in e)
    for x in reversed(queue[1:]):
        if ends[x] % 2:
            selected.add(edge(x, parent[x]))
            ends[parent[x]] += 1
    assert ends[root] % 2 == 0
    # Short connectors between components, bought in both directions.
    pieces = [{x} for x in live]

    def merge(pair):
        i, j = pair
        p = next(x for x in pieces if i in x)
        q = next(x for x in pieces if j in x)
        if p != q:
            pieces.remove(q)
            p.update(q)
            return True
        return False

    walks = Counter(sorted(selected))
    for p in sorted(selected):
        merge(p)
    while True:
        targets = [x for x in pieces if len(x) > 1]
        if len(targets) == 1:
            break
        q = sorted(targets[0])
        prev = {i: None for i in q}
        for v in q:
            if any(v in x for x in targets[1:]):
                break
            for j in sorted(a[v]):
                if j in parent and j not in prev:
                    prev[j] = v
                    q.append(j)
        else:
            raise ValueError("unreachable")
        while prev[v] is not None:
            e = edge(v, prev[v])
            walks[e] += 2
            merge(e)
            v = prev[v]

    neighbors = {i: [] for i in live}
    for (i, j), w in sorted(walks.items()):
        neighbors[i] += [j] * w
        neighbors[j] += [i] * w
    stack = [min(i for i in live if neighbors[i])]
    answer = []
    while stack:
        i = stack[-1]
        if neighbors[i]:
            j = neighbors[i].pop()
            neighbors[j].remove(i)
            stack.append(j)
        else:
            answer.append(stack.pop())
    assert answer[0] == answer[-1] and len(answer) == walks.total() + 1
    return answer[:-1]


def signature(path, labels):
    return reduce(
        xor,
        (labels[edge(i, j)] for i, j in zip(path, path[1:] + path[:1], strict=True)),
    )


def short(a, labels, z, limit):
    adj = {i: sorted(x for x in nbr if x >= 15) for i, nbr in enumerate(a) if i >= 15}
    pairs = [z[i] | z[j] for i, j in combinations(range(15), 2) if j not in a[i]]
    lengths = Counter()
    values = {}
    for start in adj:
        queue = [start]
        dist = {start: 0}
        for i in queue:
            for j in adj[i]:
                if j >= start and j not in dist:
                    dist[j] = dist[i] + 1
                    queue.append(j)

        def visit(t, h, dist=dist):
            x = t[-1]
            for j in adj[x]:
                if j == t[0] and len(t) >= 3 and t[1] < x:
                    val = h ^ labels[edge(x, j)]
                    lengths[len(t)] += 1
                    values[val] = len(t)
                elif j > t[0] and dist[j] + len(t) <= limit and j not in t:
                    visit((*t, j), h ^ labels[edge(x, j)])

        visit((start,), 0)
    minimum = min(lengths)
    assert limit < minimum * 3
    types = set(values)
    for i, x in values.items():
        if x + minimum <= limit:
            types.update(i ^ j for j, y in values.items() if x + y <= limit)
    best = max(sum(bool(t & p) for p in pairs) for t in types)
    return {"circuits": lengths, "types": len(types), "best": best}


def run():
    a, _e, _f, _t, labels, tree, wires, cycles, z = sphere()
    assert rank(cycles) == len(wires) == 71
    matrix, spans = design(cycles, z)
    paths = [
        lift_walk(a, tree, wires, [(q >> k) & 1 for q in matrix]) for k in range(16)
    ]
    paths.append(lift_walk(a, tree, wires, [q.bit_count() % 2 for q in matrix]))
    obs = [signature(q, labels) for q in paths]
    assert reduce(xor, obs) == 0
    assert rank(obs) == 16
    for i, j in combinations(range(15), 2):
        check = 14 if j in a[i] else 16
        assert rank(q & (z[i] | z[j]) for q in obs) == check
    assert all(rank(q & u for q in obs) == 8 for u in z)
    tests = short(a, labels, z, 12)
    return {
        "span": spans,
        "assembly": matrix,
        "walks": paths,
        "steps": [len(p) for p in paths],
        "short": tests,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
