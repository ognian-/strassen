"""Minimum travel for a fixed multiset of directed detours at one root."""

from collections import Counter, defaultdict, deque

from .loops import inverse


def steiner(nodes, goals, edges):
    """Minimum edges of a connected subgraph meeting all contracted terminals."""
    links = defaultdict(list)
    for k, (a, b) in enumerate(edges):
        if a != b:
            links[a].append((b, k))
            links[b].append((a, k))
    full = (1 << len(goals)) - 1
    best = {}
    for mask in range(1, full + 1):
        row = {}
        if not mask & (mask - 1):
            row[goals[mask.bit_length() - 1]] = (0, ())
        else:
            sub = (mask - 1) & mask
            while sub:
                if sub < (mask ^ sub):
                    x, y = best[sub], best[mask ^ sub]
                    for i in nodes:
                        c = x[i][0] + y[i][0]
                        if i not in row or c < row[i][0]:
                            row[i] = (c, x[i][1] + y[i][1])
                sub = (sub - 1) & mask
        q = deque(row)
        while q:
            i = q.popleft()
            c, used = row[i]
            for j, k in links[i]:
                if j not in row or c + 1 < row[j][0]:
                    row[j] = (c + 1, used + (k,))
                    q.append(j)
        assert len(row) == len(nodes)
        best[mask] = row
    cost, selected = best[full][goals[0]]
    assert len(set(selected)) == len(selected) == cost
    return selected


def connect(paths):
    """Each word has the long stem first, its chord and the shorter return."""
    nodes = {()}
    tree = Counter()
    essential = []
    for p, c in paths:
        d = len(p) // 2
        assert len(p) == 2 * d and c
        u, v = tuple(p[:d]), tuple(inverse(p[d + 1 :]))
        for z, r in ((u, c), (v, -c)):
            for h in range(1, len(z) + 1):
                nodes.add(z[:h])
                tree[z[:h]] += r
        arc = (u, v, p[d]) if c > 0 else (v, u, -p[d])
        essential.extend([arc] * abs(c))
    for z, b in sorted(tree.items()):
        arc = (z[:-1], z, z[-1]) if b > 0 else (z, z[:-1], -z[-1])
        essential.extend([arc] * abs(b))
    parent = {v: v for v in nodes}

    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v

    balance = Counter()
    for u, v, r in essential:
        parent[find(u)] = find(v)
        balance[u] += 1
        balance[v] -= 1
    assert not any(balance.values())
    goals = sorted({find(())} | {find(u) for u, v, r in essential})
    keys = sorted(tree)
    edges = [(find(z[:-1]), find(z)) for z in keys]
    extra = steiner(sorted({find(u) for u in nodes}), goals, edges)
    full = list(essential)
    for j in extra:
        z = keys[j]
        full.extend([(z[:-1], z, z[-1]), (z, z[:-1], -z[-1])])
    adj = defaultdict(list)
    for u, v, r in full:
        adj[u].append((v, r))
    stack = [((), 0)]
    word = []
    while stack:
        u, _ = stack[-1]
        if adj[u]:
            stack.append(adj[u].pop())
        else:
            v, r = stack.pop()
            if r:
                word.append(r)
    word.reverse()
    assert len(word) == len(full)
    return word, [len(essential), len(goals), len(extra)]
