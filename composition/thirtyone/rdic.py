"""Minimum state counts from conflicting pairs and whole incoming sets."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..thirty import rdic as prior
from ..twentynine.rdic import base, engine, reach


def solve(
    keys, offers, opt, accept=None, optimize=None, boundary=None, coloring_cache=None
):
    """Scope coloring_cache to one fixed set of keys, offers and optimum costs."""
    if coloring_cache is not None and accept is not None:
        raise ValueError("Acceptance depends on the trial")

    @cache
    def menu(k, r):
        return tuple(x for x, c, u, v, ts in offers(k) if ts[r] == opt(k, r)[0])

    @cache
    def conflict(k, r, a, s, b):
        if menu(k, r) != menu(k, s):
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
    reuse = bool(boundary)
    if reuse:
        splits = boundary["splits"]
    for addr, bits in () if reuse else keys.items():
        stats["histories"] += sum(v.bit_count() for v in bits)
        stats["credits"] += sum(bool(v) for v in bits)
        bad = list(collisions(addr[0], bits))
        if bad:
            splits[addr] = bad
    incoming = {addr: set() for addr in splits}
    if reuse:
        incoming = {a: v.copy() for a, v in boundary["incoming"].items()}
    elif boundary is not None:
        boundary.update(splits=splits, incoming={a: set() for a in splits})
    results = []
    example = None
    for addr, bits in reversed(keys.items()):
        if reuse and addr not in splits:
            continue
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
            # A fixed catalogue determines the conflict graph and first colouring
            # from the complete incoming groups. The caller still chooses a new
            # colouring at every visit. Never cache that choice.
            key = addr, tuple(groups)
            if coloring_cache is not None and key in coloring_cache:
                adj, clique, first = coloring_cache[key]
                col = first.copy()
            else:
                assert not any(collide(g) for g in groups)
                adj = [[] for g in groups]
                for a, b in combinations(range(len(groups)), 2):
                    if collide(union(groups[a], groups[b])):
                        adj[a].append(b)
                        adj[b].append(a)
                # Lower bound from the largest actual balance per credit.
                labels = [t for t, b in enumerate(bits) if b]
                clique = max(
                    v
                    for v in range(2, len(labels) + 1)
                    if any(
                        all(
                            conflict(
                                k,
                                r,
                                bits[r].bit_length() - 1,
                                s,
                                bits[s].bit_length() - 1,
                            )
                            for r, s in combinations(g, 2)
                        )
                        for g in combinations(labels, v)
                    )
                )
                col = {}

                def color(n):
                    if len(col) == len(groups):
                        if accept is None:
                            return True
                        blocks = [(0,) * 4] * n
                        for j, v in enumerate(groups):
                            blocks[col[j]] = union(blocks[col[j]], v)
                        return accept(k, blocks)

                    def forbidden(j):
                        return {col[h] for h in adj[j] if h in col}

                    j = max(
                        (j for j in range(len(groups)) if j not in col),
                        key=lambda j: (len(forbidden(j)), len(adj[j])),
                    )
                    for c in range(min(n, len(set(col.values())) + 1)):
                        if c in forbidden(j):
                            continue
                        col[j] = c
                        if color(n):
                            return True
                        del col[j]
                    return False

                n = next(n for n in range(clique, len(groups) + 1) if color(n))
                if coloring_cache is not None:
                    coloring_cache[key] = adj, clique, col.copy()
            stats["lower_extra"] += clique - 1
            if optimize is not None:
                col = optimize(addr, groups, adj, col)
                assert all(col[i] != col[j] for i in col for j in adj[i])
            blocks = [(0,) * 4] * (1 + max(col.values()))
            for n, g in enumerate(groups):
                blocks[col[n]] = union(blocks[col[n]], g)
            assert all(not collide(g) for g in blocks)
            stats["overlap"] += int(
                any(a & b for u, v in combinations(blocks, 2) for a, b in zip(u, v))
            )
            stats["forced"] += int(all(v[-1] > 0 for v in bad))
            results.append([k, i, bits, bad[0], blocks, len(groups)])
        else:
            blocks = [bits]
        if any(sum(g.bit_count() for g in block) >= 3 for block in blocks):
            for block in blocks:
                if sum(g.bit_count() for g in block) < 3:
                    continue
                for x, c, u, v, ts in offers(k):
                    for y, d in ((u, 1), (v, 0)):
                        if not y:
                            continue
                        dest = [
                            (z - d, a - c)
                            for z, g in enumerate(block)
                            for a in base.positions(g)
                            if a >= ts[z]
                        ]
                        if len(dest) < 3:
                            continue
                        stats["restricted"] += 1
                        if example is None or len(dest) < len(example[4]):
                            assert all(
                                not conflict(y, r, a, s, b)
                                for (r, a), (s, b) in combinations(sorted(dest), 2)
                            )
                            example = [
                                addr,
                                block,
                                x,
                                d,
                                dest,
                                y,
                                [menu(y, r) for r, a in dest],
                            ]
        for block in blocks:
            r = next(t for t, g in enumerate(block) if g)
            assert menu(k, r) and all(
                menu(k, z) == menu(k, r) for z, g in enumerate(block) if g
            )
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
                        if boundary is not None and addr not in splits:
                            boundary["incoming"][y, i].add(tuple(g))
    assert not incoming
    return dict(
        observations=len(keys),
        width=len(keys) + sum(len(t[4]) - 1 for t in results),
        counts=stats,
        restricted=example,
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
    ctrl = [prior.solve(g, offers, opt)["width"] for g in (keys, roles)]
    assert ctrl == [55342, 44725]
    return dict(
        control=ctrl, tied=[solve(group, offers, opt) for group in (keys, roles)]
    )
