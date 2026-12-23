"""Leave either member of a forced collision out of the pool."""

from concurrent.futures import ProcessPoolExecutor

from ..fortythree import rdic


def split(i):
    return [i, rdic.run({}, None, i, capture=True)]


def run(times, inputs):
    with ProcessPoolExecutor(2) as pool:
        return list(pool.map(split, [11372, 11807]))


def verify_gap(row):
    """Enumerate possible paid bits, contracting every unpaid equality."""
    from collections import defaultdict
    from itertools import combinations

    _, n, colors, price, lower, _, (groups, adj, assignment) = row
    assert len(groups) == len(adj) == len(assignment) == n
    assert max(assignment) < colors and min(assignment) >= 0 and price > lower
    blocks = defaultdict(set)
    edges = set()
    for i, group in enumerate(groups):
        for j in adj[i]:
            assert i in adj[j] and assignment[i] != assignment[j]
            edges.add((min(i, j), max(i, j)))
        for channel, t in enumerate(group):
            while t:
                blocks[channel, t & -t].add(i)
                t &= t - 1
    counts = [len({assignment[i] for i in v}) for v in blocks.values()]
    assert price == sum(c * (c - 1) // 2 for c in counts)
    shared = [sorted(v) for v in blocks.values() if len(v) > 1]

    def possible(allowed):
        component = list(range(n))

        def find(i):
            while component[i] != i:
                i = component[i]
            return i

        for b, V in enumerate(shared):
            if b in allowed:
                continue
            for i in V[1:]:
                component[find(i)] = find(V[0])
        graph = defaultdict(set)
        for i, j in edges:
            a, b = find(i), find(j)
            if a == b:
                return False
            graph[a].add(b)
            graph[b].add(a)

        def paint(remaining, labels):
            if not remaining:
                return True
            i = max(
                remaining, key=lambda j: (len(graph[j] & labels.keys()), len(graph[j]))
            )
            used = {labels[j] for j in graph[i] & labels.keys()}
            return any(
                paint(remaining - {i}, {**labels, i: c})
                for c in range(min(colors, 1 + len(set(labels.values()))))
                if c not in used
            )

        return paint(set(graph), {})

    assert len(shared) >= price
    # A colouring below price can pay on at most price-1 different bits.
    # Pad the allowed set to exactly that many. Every other bit is monochrome.
    tests = 0
    for allowed in combinations(range(len(shared)), price - 1):
        assert not possible(allowed)
        tests += 1
    return [len(shared), tests]
