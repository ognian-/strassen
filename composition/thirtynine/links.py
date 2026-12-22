"""Shortest bridges, charge for transport and restrictions of the common order."""

from heapq import heappop, heappush
from collections import defaultdict, Counter
from functools import cache
from ..thirtyeight import links
from .common import get


def word(v):
    _, p, d = v
    return p[:d] + (0,) + p[d:]


def suffix(v, w):
    a, b = word(v), word(w)
    return next((i for i, (x, y) in enumerate(zip(a[::-1], b[::-1])) if x != y), 0)


def bridges(orig, seed, G):
    if orig == seed:
        return []
    orders = {v[1] for v in orig}

    def route(kind):
        heap = []
        for v in sorted(seed):
            heappush(heap, (0, 0, (v,), frozenset()))
        seen = set()
        while heap:
            a, b, path, paid = heappop(heap)
            v = path[-1]
            if v in orig - seed:
                return [a, b, path, sorted(paid)]
            key = v, paid
            if key in seen:
                continue
            seen.add(key)
            for w in sorted(G[v]):
                h = suffix(w, v)
                q = paid | {w[1]} if kind == 2 and w[1] not in orders else paid
                x, y = [(1, h), (h, 1), (len(q) - len(paid), 1)][kind]
                heappush(heap, (a + x, b + y, path + (w,), q))

    return list(map(route, range(3)))


def restrict(G, priorities):
    # Intervals freeze the marked prefix and suffix. Restrict each
    # connected component independently, including operand-only changes.
    letters = set(word(next(iter(G))))
    counts = Counter(tuple(x for x in p if x in letters) for p in priorities)
    local = list(counts)
    full = (1 << len(local)) - 1

    @cache
    def wins(a, b):
        return sum(1 << j for j, p in enumerate(local) if p.index(a) < p.index(b))

    def compare(v, w):
        for a, b in zip(word(v), word(w)):
            if a != b:
                return wins(a, b)
        return full if v[0] < w[0] else 0

    comps = 0
    bad = 0
    failed = 0
    first = None
    for d in range(len(letters) + 1):
        for j in range(len(letters) + 1 - d):
            by = defaultdict(set)
            for v in G:
                p = word(v)
                by[p[:j], p[j + d :]].add(v)
            for (head, end), S in sorted(by.items()):
                rest = S.copy()
                while rest:
                    src = min(rest)
                    queue = [src]
                    rest.remove(src)
                    covered = dup = 0
                    rows = []
                    for v in queue:
                        mask = full
                        for w in sorted(G[v] & S):
                            mask &= compare(v, w)
                            if w in rest:
                                rest.remove(w)
                                queue.append(w)
                        if mask:
                            rows.append((v, mask))
                        dup |= covered & mask
                        covered |= mask
                    assert covered == full
                    comps += 1
                    if dup:
                        failed += 1
                        bad |= dup
                        if first is None:
                            k = (dup & -dup).bit_length() - 1
                            first = [
                                d,
                                head,
                                end,
                                local[k],
                                [v for v, m in rows if m >> k & 1][:2],
                                len(queue),
                            ]
    return [
        comps,
        failed,
        len(local),
        sum(n for i, n in enumerate(counts.values()) if bad >> i & 1),
        first,
    ]


def run(times, inputs):
    logs = []
    graphs = []

    def inspect(orig, seed, G, mode):
        if orig is None:
            for i, g in enumerate(graphs):
                logs[i][1] = restrict(g, mode)
            return
        if not mode:
            logs.append([[], None])
        if mode:
            graphs.append(G)
        logs[-1][0].append(bridges(orig, seed, G))

    old = links.run(times, inputs, inspect)
    assert old["common"] == get("links")["common"]
    return logs
