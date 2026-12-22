from ..thirtysix.common import get
from itertools import product
from functools import cache


def observe(t, d, cut):
    if cut < 0:
        direction = t[d] > t[d - 1]
        return bool((-cut) >> (t[d] + 3 * direction) & 1)
    if cut == 0:
        if d == 1:
            return t[1] > t[0]
        return (t[d] > t[d - 1]) != (t[d - 1] > t[d - 2])
    return t[d] >= cut


def game(loss, b, c, known, thresholds=(2,)):
    histories = [
        t for t in product(range(3), repeat=4) if all(i != j for i, j in zip(t, t[1:]))
    ]

    @cache
    def step(old, U, d):
        if d == 4:
            return max(v for _, v in U)

        def action(V):
            return min(
                c * (k != old) + step(k, tuple((t, v + q[t[d]]) for t, v in V), d + 1)
                for k, q in enumerate(loss)
            )

        return min(
            action(U),
            *(
                b
                + max(
                    action(V)
                    for s in (0, 1)
                    if (V := tuple((t, v) for t, v in U if observe(t, d, cut) == s))
                )
                for cut in thresholds
            ),
        )

    if known:
        return max(
            min(
                step(k, tuple((t, 0) for t in histories if t[0] == i), 1)
                for k, q in enumerate(loss)
                if q[i] == min(x[i] for x in loss)
            )
            for i in range(3)
        )
    return min(step(k, tuple((t, 0) for t in histories), 1) for k in range(len(loss)))


def forget(loss, b, c, known, cuts, fee):
    T = [
        t for t in product(range(3), repeat=4) if all(i != j for i, j in zip(t, t[1:]))
    ]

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

    def play(U, starts):
        best = None
        for k in starts:
            for q, parts in queries(U, 1):
                menus = [branch(V, k, q) for V in parts]
                for x, G, u in menus[0]:
                    if best and x >= best[0]:
                        break
                    for y, H, v in menus[1] if len(menus) == 2 else [(0, {}, None)]:
                        if best and y >= best[0]:
                            break
                        both = {**G, **H}
                        for j in G.keys() & H.keys():
                            both[j] = G[j] + H[j]
                        # Forget the penultimate state, keep its response bit.
                        h = []
                        for i in {p[1] for p in both}:
                            group = {p: V for p, V in both.items() if p[1] == i}
                            totals = tuple(
                                (t, v, p[-1]) for p, V in group.items() for t, v in V
                            )

                            def fixed(cut):
                                return max(
                                    min(
                                        max(
                                            v
                                            + b * (cut is not None)
                                            + c * (a != prev)
                                            + row[t[3]]
                                            for t, v, prev in g
                                        )
                                        for a, row in enumerate(loss)
                                    )
                                    for choice in (0, 1)
                                    if (
                                        g := [
                                            (t, v, loss_value)
                                            for t, v, loss_value in totals
                                            if (
                                                observe(t, 3, cut)
                                                if cut is not None
                                                else 0
                                            )
                                            == choice
                                        ]
                                    )
                                )

                            common = min(fixed(cut) for cut in (None, *cuts))
                            split = max(final(p[-1], V)[0] for p, V in group.items())
                            h.append([i, [min(common, split + fee), common, split]])
                        cost = max(z[0] for _, z in h)
                        if not best or cost < best[0]:
                            best = [cost, k, q, u, v, h]
                        if best[0] == x:
                            break
        return best

    if known:
        return max(
            (
                play(
                    [(t, 0) for t in T if t[0] == i],
                    [k for k, L in enumerate(loss) if L[i] == min(x[i] for x in loss)],
                )
                for i in range(3)
            ),
            key=lambda t: t[0],
        )
    return play([(t, 0) for t in T], range(len(loss)))


def run(times, inputs):
    from ..forty.common import get as control

    out = []
    for (_, S, loss, results), (_, _, prev) in zip(
        get("optics")["phase"], control("phase"), strict=True
    ):
        panel = []
        for b, c, old, rich, _ in prev:
            if old == rich:
                continue
            groups = []
            for j, k, cuts in product(range(2), [False, True], [(0,), (0, 1, 2)]):
                L = [tuple(v[j] for v in row) for row in loss]
                full = game(L, b * S, c * S, k, cuts)
                paid = forget(L, b * S, c * S, k, cuts, 10**120)
                one = forget(L, b * S, c * S, k, cuts, S)
                assert full <= paid[0]
                groups.append(
                    [
                        j,
                        k,
                        cuts,
                        (old if len(cuts) == 1 else rich)[j][k],
                        full,
                        paid,
                        one,
                    ]
                )
            panel.append([b, c, groups])
        out.append(panel)
    return out
