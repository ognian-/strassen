"""Minimum state counts from conflicting pairs and whole incoming sets."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..twentynine.rdic import base, engine, reach


def solve(keys, offers, opt):
    @cache
    def conflict(k, r, a, s, b):
        if b < opt(k, r)[0]:
            return -1
        for x, c, u, v, ts in offers(k):
            if a < ts[r] or b < ts[s]:
                continue
            if u and conflict(u, r - 1, a - c, s - 1, b - c):
                return 2 * x + 1
            if v and conflict(v, r, a - c, s, b - c):
                return 2 * x
        return 0

    def collisions(k, g):
        for r, s in combinations([i for i, n in enumerate(g) if n], 2):
            for a, b in product(base.positions(g[r]), base.positions(g[s])):
                cause = conflict(k, r, a, s, b)
                if cause:
                    yield r, a, s, b, cause

    splits = {}
    stats = Counter()
    for addr, bits in keys.items():
        stats["histories"] += sum(v.bit_count() for v in bits)
        stats["credits"] += sum(bool(v) for v in bits)
        bad = list(collisions(addr[0], bits))
        if bad:
            splits[addr] = bad
    incoming = {addr: set() for addr in splits}
    results = []
    for addr, bits in reversed(keys.items()):
        k, i = addr
        if addr in splits:
            bad = splits[addr]
            asks = incoming.pop(addr)
            asks.update(
                tuple(1 << a if r == t else 0 for t in range(4))
                for r, b in enumerate(bits)
                for a in base.positions(b)
            )

            def collide(g):
                return any(g[r] >> a & 1 and g[s] >> b & 1 for r, a, s, b, _ in bad)

            def union(u, v):
                return tuple(x | y for x, y in zip(u, v, strict=True))

            groups = sorted(asks)
            assert not any(collide(g) for g in groups)
            adj = [[] for g in groups]
            for a, b in combinations(range(len(groups)), 2):
                if collide(union(groups[a], groups[b])):
                    adj[a].append(b)
                    adj[b].append(a)
            col = {}
            for a in range(len(groups)):
                if a in col:
                    continue
                col[a] = 0
                stack = [a]
                while stack:
                    n = stack.pop()
                    for j in adj[n]:
                        if j not in col:
                            stack.append(j)
                            col[j] = 1 - col[n]
                        assert col[j] != col[n], (addr, groups, adj)
            blocks = [(0,) * 4] * 2
            for n, g in enumerate(groups):
                blocks[col[n]] = union(blocks[col[n]], g)
            assert all(not collide(g) for g in blocks)
            stats["overlap"] += int(any(a & b for a, b in zip(*blocks)))
            stats["forced"] += int(all(v[-1] > 0 for v in bad))
            results.append([k, i, bits, bad[0], blocks, len(groups)])
        else:
            blocks = [bits]
        for block in blocks:
            r = next(t for t, g in enumerate(block) if g)
            assert all(not b & ((1 << opt(k, r)[0]) - 1) for b in block)
            for x, c, u, v, ts in offers(k):
                if not any(b >> t for b, t in zip(block, ts, strict=True)):
                    continue
                stats["questions"] += 1
                for y, d in ((u, 1), (v, 0)):
                    if y and (y, i) in splits:
                        g = [0] * 4
                        for z in range(d, 4):
                            g[z - d] = (block[z] & (-1 << ts[z])) >> c
                        assert any(g) and all(not q & ~h for q, h in zip(g, keys[y, i]))
                        incoming[y, i].add(tuple(g))
    assert not incoming
    return dict(
        observations=len(keys),
        width=len(keys) + len(results),
        counts=stats,
        blocks=results,
    )


def run(times, inputs):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    roles = {}
    for (k, _), bits in keys.items():
        v = roles.setdefault((k, -1), [0] * 4)
        for r, b in enumerate(bits):
            v[r] |= b
    return [solve(group, offers, opt) for group in (keys, roles)]
