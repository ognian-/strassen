from ..thirtysix.common import get
from itertools import product
from functools import cache


def observe(t, d, cut):
    if t[0] >= 3:
        t = tuple(v - 3 for v in t)
    if cut < 0:
        direction = t[d] > t[d - 1]
        return bool((-cut) >> (t[d] + 3 * direction) & 1)
    if cut == 0:
        if d == 1:
            return t[1] > t[0]
        return (t[d] > t[d - 1]) != (t[d - 1] > t[d - 2])
    return t[d] >= cut


def forget(loss, b, c, known, cuts, fee, unit, crossed=False):
    T = [
        t for t in product(range(3), repeat=4) if all(i != j for i, j in zip(t, t[1:]))
    ]

    if crossed:
        T += [tuple(v + 3 for v in t) for t in T]

    def queries(U, d):
        yield (None, [U])
        if not cuts:
            return
        for cut in cuts:
            parts = [[p for p in U if observe(p[0], d, cut) == i] for i in [0, 1]]
            if all(parts):
                yield (cut, parts)

    def actions(V, d, k, cut):
        for a, L in enumerate(loss):
            yield (
                a,
                tuple(
                    (t, v + c * (a != k) + b * (cut is not None) + L[t[d]])
                    for t, v in V
                ),
            )

    @cache
    def final(a, U):
        return min(
            (
                max(
                    min(max(v for t, v in W) for k, W in actions(V, 3, a, q))
                    for V in parts
                ),
                -1 if q is None else q,
            )
            for q, parts in queries(U, 3)
        )

    def branch(V, start, q):
        # The last decision sees query 2, its answer and the chosen
        # action. Neither the first reply nor action 1 is retained.
        rows = []
        for a, W in actions(V, 1, start, q):
            for r, sub in queries(W, 2):
                for option in product(*(actions(X, 2, a, r) for X in sub)):
                    groups = {(r, i, k): t for i, (k, t) in enumerate(option)}
                    cost = max(final(k, t)[0] for (_, _, k), t in groups.items())
                    rows.append((cost, groups, [a, r, [k for k, t in option]]))
        return sorted(rows, key=lambda t: t[0])

    @cache
    def score(totals):
        def read(cut):
            answers = []
            for choice in (0, 1):
                g = [
                    (t, v, prev)
                    for t, v, prev in totals
                    if (
                        cut < 0
                        and choice == 0
                        or cut >= 0
                        and observe(t, 3, cut) == choice
                    )
                ]
                if g:
                    answers.append(
                        min(
                            (
                                max(
                                    v + b * (cut >= 0) + c * (a != prev) + row[t[3]]
                                    for t, v, prev in g
                                ),
                                a,
                            )
                            for a, row in enumerate(loss)
                        )
                    )
            return max(x[0] for x in answers), cut, answers

        return min(map(read, (-1, *cuts)))

    def partitions(both):
        keys = sorted(set((p[1], p[2]) for p in both))

        def extend(i, groups):
            if i == len(keys):
                yield groups
                return
            for j in range(len(groups)):
                yield from extend(
                    i + 1, groups[:j] + [groups[j] + [keys[i]]] + groups[j + 1 :]
                )
            if len(groups) < (1, 2, len(keys))[fee]:
                yield from extend(i + 1, groups + [[keys[i]]])

        yield from extend(0, [])

    def play(U, starts):
        best = None
        for k in starts:
            for q, parts in queries(U, 1):
                menus = [branch(V, k, q) for V in parts]
                for x, G, u in menus[0]:
                    if best and x + unit >= best[0]:
                        break
                    for y, H, v in menus[1] if len(menus) == 2 else [(0, {}, None)]:
                        if best and y + unit >= best[0]:
                            break
                        both = {**G, **H}
                        for j in G.keys() & H.keys():
                            both[j] = G[j] + H[j]
                        for groups in partitions(both):
                            charge = len(groups) * unit
                            if best and max(x, y) + charge >= best[0]:
                                continue
                            h = []
                            for group in groups:
                                totals = tuple(
                                    (t, v, p[-1])
                                    for p, V in both.items()
                                    if p[1:] in group
                                    for t, v in V
                                )
                                h.append([group, score(totals)])
                            value = max(z[0] for _, z in h) + charge
                            if not best or value < best[0]:
                                best = [value, k, q, u, v, h]
        return best

    if known:
        return [
            play(
                [(t, 0) for t in T if t[0] == i],
                [k for k, L in enumerate(loss) if L[i] == min(x[i] for x in loss)],
            )
            for i in range(3)
        ]
    return [play([(t, 0) for t in T], range(len(loss)))]


def run(times, inputs):
    _, S, loss, _ = get("optics")["phase"][1]
    assert all(a <= b for row in loss for a, b in row)

    def replay(plan, i, j):
        cost, k, q, u, v, h = plan

        def ask(t, d, z):
            return int(z is not None and observe(t, d, z))

        bills = []
        for t in product(range(3), repeat=4):
            if (i is not None and i != t[0]) or any(a == b for a, b in zip(t, t[1:])):
                continue
            a, r, sub = [u, v][ask(t, 1, q)]
            bit = ask(t, 2, r)
            m = sub[bit]
            _, cut, ans = next(tail for group, tail in h if (bit, m) in group)
            z = ans[ask(t, 3, None if cut == -1 else cut)][1]
            bills.append(
                S
                * (
                    len(h)
                    + 256 * ((q is not None) + (r is not None) + (cut != -1))
                    + 4096 * ((k != a) + (a != m) + (m != z))
                )
                + sum(loss[x][s][j] for x, s in zip([a, m, z], t[1:]))
            )
        return max(bills)

    results = []
    for known in [False, True]:
        for mode in [0, 1, 2]:
            plans = forget(
                [[b for a, b in row] for row in loss],
                256 * S,
                4096 * S,
                known,
                (0, 1, 2),
                mode,
                S,
            )
            values = [
                [replay(p, i if known else None, j) for j in [0, 1]]
                for i, p in enumerate(plans)
            ]
            assert all(p[0] == v[1] for p, v in zip(plans, values))
            results.append([known, mode, values, plans])
    return dict(unit=S, results=results)
