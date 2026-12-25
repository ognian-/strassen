"""A necessary continuation test with sets of possible local output masks."""

from functools import cache

from ._loads import INC, MASK, table, union


def possible(locals_by_vertex, edges, ceiling, budget, preserve_idle=True):
    """Project to independent local masks, including at the idle vertices.

    Failed states close all orders in the full problem. A surviving order
    still needs to be expanded independently before it gives an upper bound.
    """
    n = len(locals_by_vertex)
    kinds = list(dict.fromkeys(locals_by_vertex))
    type_at = [kinds.index(x) for x in locals_by_vertex]
    base = [table(a)[0] for a in locals_by_vertex]
    terms = [sorted(set(a)) for a in kinds]
    future = [[union(t for t in a if t & ~x) for x in range(4096)] for a in terms]

    def count(k, start, end, p):
        # Before any newly contained local products have been issued.
        return (end & (future[k][start] | INC[7 - p])).bit_count()

    @cache
    def after_local(k, x, p, term):
        rest = [u for u in kinds[k] if u & ~x]
        rest.remove(term)
        return ((x | term) & (union(rest) | INC[7 - p])).bit_count()

    @cache
    def close(k, p, masks, bound):
        wave = [x for x in masks if count(k, x, x, p) <= bound]
        seen = set(wave)
        for x in wave:
            for t in terms[k]:
                y = x | t
                if y not in seen and after_local(k, x, p, t) <= bound:
                    wave.append(y)
                    seen.add(y)
        return tuple(sorted(seen))

    @cache
    def floor(k, p, masks):
        return min(count(k, x, x, p) for x in masks)

    @cache
    def idle(k, p, masks, bound):
        return tuple(x for x in masks if count(k, x, x, p) <= bound)

    @cache
    def endpoints(k, p, masks, c):
        if k == -1:
            return {(0, 0): set()}
        groups = {}
        for x in masks:
            y = x | MASK[c]
            costs = count(k, x, x, p), count(k, x, y, p | 1 << c)
            groups.setdefault(costs, set()).add(y)
        return groups

    @cache
    def issue(left, right, c, bound):
        a, b = endpoints(*left, c), endpoints(*right, c)
        row_L = set()
        row_R = set()
        minimum = bound + 1
        for (u, v), m in a.items():
            for (s, t), w in b.items():
                fee = max(u + s, v + t)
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
        total0 = sum(a[v] for a, v in zip(base, p, strict=True))
        sets = tuple(
            close(type_at[i], v, sets[i], ceiling - total0 + base[i][v])
            for i, v in enumerate(p)
        )
        if not all(sets):
            return
        if min(p) == 7:
            return () if all(4095 in x for x in sets) else None
        floors = [floor(type_at[i], v, sets[i]) for i, v in enumerate(p)]
        total = sum(floors)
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
            left = type_at[i], p[i], sets[i]
            right = (type_at[j], p[j], sets[j]) if j >= 0 else (-1, 0, ())
            answer = issue(left, right, c, ceiling - others)
            if answer is None:
                continue
            least, x, y = answer
            nxt = list(sets)
            if preserve_idle:
                for k, v in enumerate(p):
                    if k not in (i, j):
                        bound = ceiling - others - least + floors[k]
                        nxt[k] = idle(type_at[k], v, sets[k], bound)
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

    path = search((0,) * n, ((0,),) * n, budget)
    result = [len(seen), path]
    for f in (close, after_local, floor, idle, endpoints, issue):
        f.cache_clear()
    seen.clear()
    return result
