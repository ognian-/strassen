"""Optimize incoming arcs of three split doubletons in one arm."""

from .common import past
from ..thirtyfour.fold import triple, replay
from itertools import combinations
from functools import cache


def run(times, inputs):
    panel = {y: r for r in past(32, "fold")["literal"] for y in [r[1]]}

    @cache
    def fixed(a, b):
        return triple([panel[a], panel[b]])[0]

    def solve(tags, y, pair):
        x, _, n, g, h, _ = panel[y]
        u = list(map(tuple, g))
        origin = list(range(n)) + list(pair)
        for t in pair:
            u.append(u[t][1:])
            u[t] = u[t][:1]
        assert len(set(u)) == len(u)
        slots = [
            (j, i) for j, row in enumerate(h) for i, t in enumerate(row) if t in pair
        ]
        ids = {v: i for i, v in enumerate(slots)}
        faces = sorted(set(tags) - {y})
        price = fixed(*faces) + len(u)
        terms = [set() for _ in u]
        for other in faces:
            _, _, _, G, H, _ = panel[other]
            dest = {tuple(v): i for i, v in enumerate(G)}
            # Each node has at most one potential match on that arm.
            mapped = [dest.get(v) for v in u]
            for i, j in enumerate(mapped):
                if j is None:
                    continue
                todo = [i]
                seen = set()
                z = m = 0
                while todo:
                    k = todo.pop()
                    if k in seen:
                        continue
                    seen.add(k)
                    a = origin[k]
                    for slot, (v, w) in enumerate(zip(h[a], H[mapped[k]])):
                        if v in pair:
                            b = 1 << ids[a, slot]
                            extra = n + pair.index(v)
                            if mapped[extra] == w:
                                z |= b
                                v = extra
                            m |= b
                        if mapped[v] != w:
                            break
                        todo.append(v)
                    else:
                        continue
                    break
                else:
                    terms[i].add((m, z))
        clauses = [tuple(sorted(t)) for t in terms if t and (0, 0) not in t]
        price -= sum((0, 0) in t for t in terms)
        # One node can save only one unit. Branch on a violated preference.
        if not clauses:
            gain, bits = 0, 0
        else:
            # Count repeated constraints separately and branch on conflicting bits.
            def visit(mask, z):
                nonlocal gain, bits
                available = [
                    [(a, b) for a, b in t if not (b ^ z) & a & mask] for t in clauses
                ]
                available = [t for t in available if t]
                if len(available) <= gain:
                    return
                yes = no = 0
                for t in available:
                    a, b = t[0]
                    yes |= b
                    no |= a ^ b
                conflict = yes & no
                if not conflict:
                    gain, bits = len(available), yes | z
                    return
                b = conflict & -conflict
                visit(mask | b, z)
                visit(mask | b, z | b)

            gain = bits = 0
            visit(0, 0)
        return price - gain, bits, slots, u

    @cache
    def conditions(y, j):
        _, _, n, G, H, _ = panel[y]
        _, _, _, P, Q, _ = panel[j]
        own = {x: i for i, g in enumerate(P) for x in g}
        data = {}
        for i, g in enumerate(G):
            for x in g:
                todo = [(i, own[x])]
                seen = set()
                must = (1 << i) if x != g[0] else 0
                forbid = 0
                while todo:
                    a, b = todo.pop()
                    if (a, b) in seen:
                        continue
                    seen.add((a, b))
                    if G[a] == P[b]:
                        if len(G[a]) > 1:
                            forbid |= 1 << a
                    elif len(P[b]) == 1 and P[b][0] in G[a]:
                        must |= 1 << a
                    else:
                        break
                    if must & forbid or must.bit_count() > 3:
                        break
                    todo.extend(zip(H[a], Q[b]))
                else:
                    data[x] = (must, forbid)
        return data

    from collections import Counter

    bounds = []
    todo = []
    for tags, initial in sorted(past(34, "fold")["triples"], key=lambda t: t[1]):
        for y in tags:
            a, b = sorted(set(tags) - {y})
            A, B = conditions(y, a), conditions(y, b)
            # Union by inclusion-exclusion. Each literal counts at most once.
            weights = Counter()
            for sign, R in [
                (1, A),
                (1, B),
                (
                    -1,
                    {
                        x: (A[x][0] | B[x][0], A[x][1] | B[x][1])
                        for x in A.keys() & B.keys()
                    },
                ),
            ]:
                for m, f in R.values():
                    if m & f or m.bit_count() > 3:
                        continue
                    v = []
                    while f:
                        t = f & -f
                        v.append(t)
                        f -= t
                    for k in range(4 - m.bit_count()):
                        for part in combinations(v, k):
                            weights[m | sum(part)] += sign * (-1) ** k
            n = panel[y][2]
            init = fixed(a, b) + n + 3 - weights[0]
            cnt = Counter()
            for u, v, w in combinations(
                [i for i, g in enumerate(panel[y][3]) if len(g) == 2], 3
            ):
                x, z, third = 1 << u, 1 << v, 1 << w
                lb = (
                    init
                    - weights[x]
                    - weights[z]
                    - weights[third]
                    - weights[x | z]
                    - weights[x | third]
                    - weights[z | third]
                    - weights[x | z | third]
                )
                cnt[lb] += 1
                if lb <= 1025:
                    todo.append((lb, tags, y, (u, v, w)))
            bounds.append([tags, y, sorted(cnt.items())])
    best = None
    checked = 0
    for low, tags, y, pair in sorted(todo):
        if best and best[0] <= low:
            break
        checked += 1
        cost, bits, slots, u = solve(tags, y, pair)
        assert cost >= low
        if not best or cost < best[0]:
            best = [cost, y, pair, bits, slots, u, tags]
    assert best
    tags = best.pop()
    cost, y, pair, bits, slots, u = best
    x, _, n, g, h, _ = panel[y]
    v = [r[:] for r in h]
    for i, (a, b) in enumerate(slots):
        if bits >> i & 1:
            v[a][b] = n + pair.index(v[a][b])
    v.extend(v[t][:] for t in pair)
    arms = [
        [x, y, n + 3, [list(q) for q in u], v, None] if j == y else panel[j]
        for j in tags
    ]
    r, cl, go = triple(arms)
    assert r == cost
    for x, j, m, G, H, _ in arms:
        replay(x, j, G, H)
        assert all(go[cl[j, a]] == [cl[j, t] for t in row] for a, row in enumerate(H))
    return dict(bounds=bounds, checked=checked, best=best[:-1], tags=tags)
