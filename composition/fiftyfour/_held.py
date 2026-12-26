"""Independent continuation domains for delayed writes on the old cube.

Reverse traversal charges the arithmetic slot at the opposite cut. A
projection that survives in either direction still needs a physical replay.
"""

from functools import cache

from ..fiftythree._loads import INC, MASK, table, union


def possible(locals_by_vertex, edges, ceiling, budget, mode):
    assert mode in ("reverse", "forward", "fixed")
    reverse = mode == "reverse"
    fixed = mode == "fixed"
    n = len(locals_by_vertex)
    kinds = list(dict.fromkeys(locals_by_vertex))
    type_at = [kinds.index(x) for x in locals_by_vertex]
    base = [table(a)[0] for a in locals_by_vertex]
    terms = [sorted(set(a)) for a in kinds]
    future = [[union(t for t in a if t & ~x) for x in range(4096)] for a in terms]

    # The low bits are the introduced coordinates. The upper bits
    # describe mandatory locals, including undrained newly exposed jobs.
    def bill(m, p):
        return ((m & 4095) & ((m >> 12) | INC[7 - p])).bit_count()

    @cache
    def after(k, x, t):
        rest = [a for a in kinds[k] if a & ~x]
        rest.remove(t)
        return (x | t) | (union(rest) << 12)

    @cache
    def close(k, p, masks, bound, empty):
        seen = set()
        wave = []

        def add(m, local):
            h = bill(m, p)
            # Reverse local arithmetic must pay at the exit.
            if h + int(local if reverse else (empty or fixed)) > bound:
                return
            if reverse or h < bound:
                # Forget contained pending locals. They introduce no
                # new bit. This can only improve subsequent feasibility.
                x = m & 4095
                t = x | (future[k][x] << 12)
                if t not in seen:
                    seen.add(t)
                    wave.append(x)
            else:
                # All slots could be full. Only a remote delivery can
                # make progress here, so remember the pending union.
                seen.add(m)

        for t in masks:
            add(t, False)
        for x in wave:
            for t in terms[k]:
                y = x | t
                if y == x or (y | (future[k][y] << 12)) in seen:
                    continue
                add(after(k, x, t), True)
        return tuple(sorted(seen))

    @cache
    def floor(p, masks):
        return min(bill(m, p) for m in masks)

    @cache
    def idle(p, masks, bound):
        return tuple(t for t in masks if bill(t, p) <= bound)

    @cache
    def endpoints(p, masks, c):
        if p < 0:
            return {(0, 0): set()}
        groups = {}
        for m in masks:
            y = m | MASK[c]
            costs = bill(m, p), bill(y, p | 1 << c)
            groups.setdefault(costs, set()).add(y)
        return groups

    @cache
    def issue(left, right, c, bound, d, empty):
        a, b = endpoints(*left, c), endpoints(*right, c)
        row_L = set()
        row_R = set()
        minimum = bound + 1
        for (u, v), m in a.items():
            for (s, t), w in b.items():
                if reverse:
                    fee = max(u + s, v + t + d + int(d <= 0))
                else:
                    fee = max(
                        u + s + int(fixed or d >= 0), v + t + d + int(fixed or empty)
                    )
                if fee <= bound:
                    minimum = min(minimum, fee)
                    row_L.update(m)
                    row_R.update(w)
        if row_L:
            return minimum, tuple(sorted(row_L)), tuple(sorted(row_R))

    seen = {}

    def search(p, sets, remaining):
        key = (p, sets)
        if seen.get(key, -1) >= remaining:
            return
        seen[key] = remaining
        held = sum(((p[i] ^ p[j]) >> c) & 1 for i, j, c in edges)
        floors = [a[v] for a, v in zip(base, p, strict=True)]
        # Each iteration tightens only prices that apply to every local
        # prefix between the preceding mark and the next one.
        while True:
            total = held + sum(floors)
            if total > ceiling:
                return
            w = tuple(
                close(type_at[i], v, sets[i], ceiling - total + floors[i], held == 0)
                for i, v in enumerate(p)
            )
            if not all(w):
                return
            updated = [floor(v, w[i]) for i, v in enumerate(p)]
            if updated == floors:
                break
            assert all(t >= a for a, t in zip(floors, updated, strict=True))
            floors = updated
        sets = w
        if min(p) == 7:
            return () if all(4095 in x for x in sets) else None
        choices = []
        for e, (i, j, c) in enumerate(edges):
            first, second = p[i] >> c & 1, p[j] >> c & 1
            if not (first or second):
                choices.append((0, e, i, j, c))
            if not first and (second or remaining):
                choices.append((1 - second, ~(2 * e), i, -1, c))
            if not second and (first or remaining):
                choices.append((1 - first, ~(2 * e + 1), j, -1, c))
        for cost, address, i, j, c in sorted(choices):
            others = total - floors[i] - (floors[j] if j >= 0 else 0)
            left = p[i], sets[i]
            right = (p[j], sets[j]) if j >= 0 else (-1, ())
            d = 0 if j >= 0 else (1 if cost else -1)
            answer = issue(left, right, c, ceiling - others, d, held + d == 0)
            if answer is None:
                continue
            least, x, y = answer
            nxt = list(sets)
            for k, v in enumerate(p):
                if k not in (i, j):
                    nxt[k] = idle(v, sets[k], ceiling - others - least + floors[k])
            q = list(p)
            nxt[i] = x
            q[i] |= 1 << c
            if j >= 0:
                nxt[j] = y
                q[j] |= 1 << c
            if all(nxt):
                answer = search(tuple(q), tuple(nxt), remaining - cost)
                if answer is not None:
                    return (address, *answer)

    path = search((0,) * n, tuple((future[i][0] << 12,) for i in type_at), budget)
    result = [len(seen), path]
    for f in (close, after, floor, idle, endpoints, issue):
        f.cache_clear()
    seen.clear()
    return result
