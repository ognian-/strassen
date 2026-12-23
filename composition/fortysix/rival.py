"""Finite first arrivals and the complete entry filtration after truncation."""

from itertools import combinations

from ..fortyfive.rival import classes, lift, panel, word


def odd_arrivals(s):
    out = {}

    def back(x, step, spent):
        if step == 11:
            return
        for e in range(1, 25 - spent):
            y, r = divmod((x << e) - s, 3)
            if r or y == 1:
                continue
            if y % 6 == 3:
                out[y] = spent + 1 + e
            if y % 3:
                back(y, step + 1, spent + 1 + e)

    back(1, 0, 0)
    return out


def edges(s):
    events = {}
    special = []

    def add(r):
        x, y, a, b = r
        key = (x // 6 % 3, y // 6 % 9, a, b)
        events[key] = min(events.get(key, 10**18), max(x, y) + 1)

    for x, y, a, b, d, e in classes(s):
        while word(x, s, 11)[1] == 1:
            x += d
            y += e
        add([x, y, a, b])
    for x, a in sorted(odd_arrivals(s).items()):
        y = lift(word(x, s, 2)[1], s)
        assert word(x, s, 11)[1] == word(y, s, 10)[1] == 1
        z = next(word(y, s, k) for k in range(1, 11) if word(y, s, k)[1] == 1)
        if z[-1] <= 23:
            q = next(word(x, s, k) for k in range(1, 12) if word(x, s, k)[1] == 1)
            assert q[-1] == a
            special.append([x, y, a, z[-1], q[2], z[2]])
            add([x, y, a, z[-1]])
    bound = 6 * 3**10
    assert {k for k, t in events.items() if t <= bound} == {
        (x // 6 % 3, y // 6 % 9, a, b) for x, y, a, b in panel(bound, s, "truncate")
    }
    return sorted(events.items()), special


def graph(rows, cut, L, R):
    g = {}
    for (x, y, a, b), t in rows:
        if t > cut:
            continue
        i = (0, x, sum(a > k for k in L))
        j = (1, y, sum(b > k for k in R))
        g.setdefault(i, set()).add(j)
        g.setdefault(j, set()).add(i)
    comp = {}
    for v in g:
        if v in comp:
            continue
        q = [v]
        comp[v] = v
        for w in q:
            for u in g[w]:
                if u not in comp:
                    comp[u] = v
                    q.append(u)
    return comp, [
        (i, next(iter(q)))
        for i, q in g.items()
        if i[0] == 0 and len(q) == 1 and len(g[next(iter(q))]) == 1
    ]


def run(times, inputs):
    result = [edges(s) for s in (-1, 1)]
    E = [r[0] for r in result]
    cuts = sorted({t for G in E for k, t in G})

    def test(t, L, R):
        (A, X), (B, Y) = [graph(a, t, L, R) for a in E]
        return [
            [(i, j) for i, j in U if i in V and j in V and V[i] != V[j]]
            for U, V in [(X, B), (Y, A)]
        ]

    rows = []
    for n in range(1, 4):
        success = []
        for h in range(n + 1):
            for L in combinations(
                sorted({a for G in E for (_, _, a, b), t in G})[:-1], h
            ):
                for R in combinations(
                    sorted({b for G in E for (_, _, a, b), t in G})[:-1], n - h
                ):
                    final = test(cuts[-1], L, R)
                    if not all(final):
                        continue
                    first = next(
                        j
                        for j in range(len(cuts) - 1, -2, -1)
                        if j < 0 or not all(test(cuts[j], L, R))
                    )
                    success.append([cuts[first + 1], L, R, final])
        rows.append([n, len(success), sorted(success)[:10]])
        if success:
            break
    fine = []
    for t in cuts:
        components = []
        for g in E:
            C, _ = graph(g, t, range(25), range(23))
            components.append([len(C), len(set(C.values()))])
        fine.append([t, components])
    assert all(n > 2 and k == 1 for n, k in fine[-1][1])
    return dict(fine=fine, data=result, cuts=cuts, plans=rows)
