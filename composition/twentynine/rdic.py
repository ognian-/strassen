"""Attained two-credit histories, pair obstructions and overlapping covers."""

from collections import Counter
from functools import cache
from itertools import chain, combinations, product

from ..twentyeight import rdic as prev
from ..twentyseven import rdic as base


def engine(credits=2):
    data, _ = prev.jobs()
    pred = base.old.masks(prev.get("rdic", prev.XXV)["keys"])
    splits, opt = base.engine(pred)

    @cache
    def offers(k):
        out = []
        for x, c in splits(k[0]):
            if c > 65:
                continue
            u, v = base.children(k, x)
            ts = tuple(
                c + max(opt(u, r - 1)[0], opt(v, r)[0]) for r in range(credits + 1)
            )
            if ts[credits] <= 65:
                out.append(
                    (
                        x,
                        c,
                        None if base.terminal(u) else u,
                        None if base.terminal(v) else v,
                        ts,
                    )
                )
        return out

    return list(chain.from_iterable(data.values())), offers, opt


def reach(rows, offers, cap=65, credits=2):
    levels = [{} for _ in range(45)]
    for i, k, *_ in rows:
        levels[44].setdefault((k, i), [0] * (credits + 1))[credits] |= 1 << cap
    for level in reversed(levels):
        for (k, i), bits in level.items():
            for x, c, u, v, ts in offers(k):
                for r, b in enumerate(bits):
                    if not b >> ts[r]:
                        continue
                    new = (b & (-1 << ts[r])) >> c
                    for y, d in ((u, 1), (v, 0)):
                        if y:
                            assert r >= d
                            levels[y[0].bit_count()].setdefault(
                                (y, i), [0] * (credits + 1)
                            )[r - d] |= new
    return {key: bits for level in levels for key, bits in level.items()}


def solve(keys, offers, opt):
    # Histories with more credits have all the ordinary choices of a
    # lower-credit history. Extra forced probes can still separate them.
    @cache
    def bad(k, r, a, s, b):
        if b < opt(k, r)[0]:
            return -1
        for x, c, u, v, ts in offers(k):
            if a < ts[r] or b < ts[s]:
                continue
            if u and bad(u, r - 1, a - c, s - 1, b - c):
                return 2 * x + 1
            if v and bad(v, r, a - c, s, b - c):
                return 2 * x
        return 0

    def incompatible(k, bits, r, s):
        for a, b in product(base.positions(bits[r]), base.positions(bits[s])):
            if bad(k, r, a, s, b):
                yield a, b

    total = Counter()
    examples = {}
    banks = {}
    splits = []
    for (k, i), bits in keys.items():
        labels = [r for r, g in enumerate(bits) if g]
        present = sum(1 << r for r in labels)
        total["distinct"] += len(labels)
        total["histories"] += sum(x.bit_count() for x in bits)
        if len(labels) == 1:
            banks[k, i] = [present]
            continue

        def feasible(mask):
            selected = [r for r in labels if mask >> r & 1]
            if len(selected) == 1:
                return True
            if any(
                b & ((1 << opt(k, selected[0])[0]) - 1)
                for r in selected
                for b in [bits[r]]
            ):
                return False
            for x, c, u, v, ts in offers(k):
                eligible = sum(1 << r for r in selected if bits[r] >> ts[r])
                if eligible.bit_count() < 2:
                    continue
                for y, d in ((u, 1), (v, 0)):
                    if y and not any((eligible >> d) & ~h == 0 for h in banks[y, i]):
                        return False
            return True

        if feasible(present):
            banks[k, i] = [present]
            continue
        possible = [1 << r for r in labels]
        if len(labels) == 3:
            possible.extend(a for a in (3, 5, 6) if feasible(a))
        maximal = [
            a for a in possible if not any(a != b and not a & ~b for b in possible)
        ]
        banks[k, i] = maximal
        edges = {
            (r, s): list(incompatible(k, bits, r, s))
            for r, s in combinations(labels, 2)
        }
        witness = next(
            (
                (r, a, s, b, bad(k, r, a, s, b))
                for (r, s), g in edges.items()
                for a, b in g
            ),
            None,
        )
        triangle = None
        if len(labels) == 3 and all(edges.values()):
            pairs = set(edges[0, 2])
            triangle = next(
                (
                    [a, b, c]
                    for a, b in edges[0, 1]
                    for h, c in edges[1, 2]
                    if b == h and (a, c) in pairs
                ),
                None,
            )
        lower = 1 + int(bool(witness)) + int(bool(triangle))
        total["lower_extra"] += lower - 1
        total["maximal_extra"] += len(maximal) - 1
        total["overlaps"] += int(sum(m.bit_count() for m in maximal) > len(labels))
        total["forced_only"] += int(
            bool(witness)
            and all(min(base.positions(bits[s])) >= opt(k, r)[0] for r, s in edges)
        )
        if witness and witness[-1] > 0:
            examples.setdefault("forced", [k, i, bits, witness])
        if triangle:
            examples.setdefault("triple", [k, i, bits, triangle])
        splits.append([k, i, bits, maximal, witness, triangle])
    # Propagate all actual input sets. Only observations requiring a
    # split need incoming sets saved. A one-state node takes all arrivals.
    split = {(tuple(k), i) for k, i, _, _, w, _ in splits if w}
    incoming = {addr: set() for addr in split}
    assert all(len(g[3]) == 2 and not g[5] for g in splits)
    chosen = {}
    for (k, i), bits in reversed(keys.items()):
        if (k, i) in split:
            asks = incoming.pop((k, i))
            labels = [r for r, g in enumerate(bits) if g]
            assert len(labels) == 2
            r, s = labels
            conflicts = list(incompatible(k, bits, r, s))

            def collide(g):
                return any(g[r] >> a & 1 and g[s] >> b & 1 for a, b in conflicts)

            asks.update(
                tuple(1 << a if h == t else 0 for h in range(3))
                for t in labels
                for a in base.positions(bits[t])
            )
            groups = sorted(asks)
            assert not any(collide(g) for g in groups)

            def union(u, v):
                return tuple(x | y for x, y in zip(u, v, strict=True))

            adj = [[] for g in groups]
            for a, b in combinations(range(len(groups)), 2):
                if collide(union(groups[a], groups[b])):
                    adj[a].append(b)
                    adj[b].append(a)
            col = {}
            for a in range(len(groups)):
                if a in col:
                    continue
                col[a] = int(bool(groups[a][s]))
                stack = [a]
                while stack:
                    n = stack.pop()
                    for j in adj[n]:
                        if j not in col:
                            stack.append(j)
                            col[j] = 1 - col[n]
                        assert col[j] != col[n]
            blocks = [(0, 0, 0)] * 2
            for n, g in enumerate(groups):
                blocks[col[n]] = union(blocks[col[n]], g)
            assert all(not collide(g) for g in blocks)
            chosen[k, i] = blocks
            total["balance_overlap"] += int(
                any(a & b for a, b in zip(*blocks, strict=True))
            )
        else:
            blocks = [bits]
        for block in blocks:
            r = next(t for t, g in enumerate(block) if g)
            floor = opt(k, r)[0]
            assert all(not bits_ & ((1 << floor) - 1) for bits_ in block)
            for x, c, u, v, ts in offers(k):
                if not any(b >> t for b, t in zip(block, ts, strict=True)):
                    continue
                total["arcs"] += 1
                for y, d in ((u, 1), (v, 0)):
                    if y and (y, i) in split:
                        g = [0] * 3
                        for z in range(d, 3):
                            g[z - d] = (block[z] & (-1 << ts[z])) >> c
                        assert any(g) and all(
                            not q & ~h for q, h in zip(g, keys[y, i], strict=True)
                        )
                        incoming[y, i].add(tuple(g))
    assert not incoming
    for row in splits:
        k, i = row[:2]
        row.append(chosen.get((tuple(k), i), [row[2]]))
    total["upper_extra"] = len(chosen)
    assert total["upper_extra"] == total["lower_extra"]
    total["observations"] = len(keys)
    bad.cache_clear()
    return dict(counts=dict(total), examples=examples, splits=splits)


def run(times, inputs):
    rows, offers, opt = engine()
    keys = reach(rows, offers)
    roles = {}
    for (k, _), bits in keys.items():
        v = roles.setdefault((k, -1), [0] * 3)
        for r, b in enumerate(bits):
            v[r] |= b
    return dict(physical=solve(keys, offers, opt), roles=solve(roles, offers, opt))
