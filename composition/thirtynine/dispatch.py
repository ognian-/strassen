"""Optimize incoming arcs of four split doubletons in one arm."""

from .common import past
from ..thirtyfour.fold import triple, replay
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

    from .common import get

    ref = get("dispatch")
    tags = ref["tags"]
    y = ref["best"][1]
    core = tuple(ref["best"][2])
    catalogue = [i for i, g in enumerate(panel[y][3]) if len(g) == 2 and i not in core]
    tried = []
    best = None
    for extra in catalogue:
        pair = core + (extra,)
        cost, bits, slots, u = solve(tags, y, pair)
        tried.append([cost, extra])
        if not best or cost < best[0]:
            best = [cost, y, pair, bits, slots, u]
    cost, y, pair, bits, slots, u = best
    x, _, n, g, h, _ = panel[y]
    v = [r[:] for r in h]
    for i, (a, b) in enumerate(slots):
        if bits >> i & 1:
            v[a][b] = n + pair.index(v[a][b])
    v.extend(v[t][:] for t in pair)
    arms = [
        [x, y, n + 4, [list(q) for q in u], v, None] if j == y else panel[j]
        for j in tags
    ]
    r, cl, go = triple(arms)
    assert r == cost
    for x, j, m, G, H, _ in arms:
        replay(x, j, G, H)
        assert all(go[cl[j, a]] == [cl[j, t] for t in row] for a, row in enumerate(H))
    # Freeze all incoming choices of the prior optimal arm.
    prev = ref["best"]

    def build(t, split, flags):
        x, _, n, G, H, _ = panel[t]
        Q = [r[:] for r in G]
        W = [r[:] for r in H]
        for j in split:
            Q.append(Q[j][1:])
            Q[j] = Q[j][:1]
        for k, r in enumerate(W):
            for i, z in enumerate(r):
                if (k, i) in flags:
                    r[i] = n + split.index(z)
        W.extend(W[j][:] for j in split)
        replay(x, t, Q, W)
        return [x, t, len(Q), Q, W, None]

    base = build(y, core, {tuple(v) for i, v in enumerate(prev[4]) if prev[3] >> i & 1})
    panel[y] = base
    fixed.cache_clear()
    other = []
    for arm in tags:
        if arm == y:
            continue
        for j, g in enumerate(panel[arm][3]):
            if len(g) != 2:
                continue
            val, m, sl, _ = solve(tags, arm, (j,))
            other.append([val, arm, j, m, sl])
    win = min(other)
    val, t, j, m, sl = win
    z = build(t, [j], {v for i, v in enumerate(sl) if m >> i & 1})
    assert triple([z if a == t else panel[a] for a in tags])[0] == val
    return dict(trials=tried, best=best[:-1], other=win, prices=[r[:3] for r in other])
