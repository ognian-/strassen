"""One physical outward response, local batch, bit, conditional outward response."""

from ..thirtythree.recovery import earlier, old, r
from itertools import combinations_with_replacement
from functools import cache


def solve_all(bits, limit=4, clean=True):
    panel = earlier("recovery")

    @cache
    def answers(queries, t):
        word = sum(((u >> t) & 1) << i for i, u in enumerate(queries))
        return (
            [(word, 0)]
            + [(word ^ (1 << i), 1) for i in range(len(queries))]
            + [
                ((word & ~(1 << i)) | (1 << (i + len(queries))), 1)
                for i in range(len(queries))
            ]
        )

    out = []
    for z, bills, sim in old("sites"):
        cases = [v["cases"][z - 1] for v in panel["panels"]]

        @cache
        def ok(g, d):
            return not g or r.bill(g, d)[0][0] <= cases[d]["target"]

        def branch(a, x, batch, d, flagged=False, shorten=False, width=bits):
            data = {}
            for t in range(6):
                if not z >> t & 1:
                    continue
                first = int(x != (a >> t & 1))
                for w, k in answers(batch, t):
                    if k + first <= 1 - int(flagged):
                        data.setdefault(w, []).append((t, first + k))
            if not flagged:
                replacement = None
                # Once the whole return is declared faulty, its
                # original value is unavailable. Try a single clean
                # replacement symbol before adding a clean probe.
                for size in range(1, limit + 1):
                    replacement = branch(a, x, batch, d, True, True, size)
                    if replacement:
                        break
                if replacement is None and clean:
                    replacement = branch(a, x, batch, d, True, False, 1)
                if replacement is None:
                    return
            for asks in combinations_with_replacement(
                [0] if shorten else r.BITS, width if flagged else 1 << width
            ):
                allowed = {}
                for w, pool in data.items():
                    choices = []
                    for sym, probe in enumerate(asks):
                        masks = [0, 0, 0]
                        for t, k in pool:
                            for y, e in answers((probe,), t):
                                if k + e <= 1 - int(flagged):
                                    masks[y] |= 1 << t
                        # The remote site can use w. The originating site
                        # can use x and sym, and sees only their union over w.
                        if all(ok(m, 1 - d) for m in masks):
                            choices.append((sym, masks))
                    if not choices:
                        break
                    allowed[w] = choices
                else:
                    # Equal local menus can take the same symbol. Merging
                    # their masks adds no candidate to the origin's union.
                    classes = {}
                    for word, options in allowed.items():
                        classes.setdefault(
                            tuple((i, tuple(m)) for i, m in options), []
                        ).append(word)
                    words = [g[0] for g in classes.values()]
                    words.sort(key=lambda w: (len(allowed[w]), -len(data[w])))

                    @cache
                    def assign(pos, masks):
                        todo = words[pos:]
                        if not todo:
                            return []
                        w, *rest = todo
                        for sym, g in allowed[w]:
                            v = list(masks)
                            for y, m in enumerate(g):
                                v[3 * sym + y] |= m
                            if all(ok(m, d) for m in v):
                                h = assign(pos + 1, tuple(v))
                                if h is not None:
                                    return [[w, sym], *h]

                    h = assign(0, (0,) * (3 * len(asks)))
                    if h is not None:
                        return [
                            replacement if not flagged else int(not shorten),
                            batch,
                            asks,
                            sorted(
                                [w, dict(h)[g[0]]] for g in classes.values() for w in g
                            ),
                        ]

        def solve(d):
            for depth in range(sim[0] + 2):
                for a in r.BITS:
                    plans = []
                    for x in range(3):
                        v = next(
                            (
                                p
                                for b in combinations_with_replacement(r.BITS, depth)
                                if (p := branch(a, x, b, d))
                            ),
                            None,
                        )
                        if not v:
                            break
                        plans.append(v)
                    if len(plans) == 3:
                        return [2 + bits + depth, a, plans]

        out.append([z, sim[0], [solve(d) for d in [0, 1]]])
    assert len(out) == 63
    return out


def run(times, inputs):
    old = solve_all(1)
    out = solve_all(2)
    result = []
    for (z, b, A), (_, _, B) in zip(old, out, strict=True):

        def price(t):
            return t[0] if t else 999

        result.append([z, b, A, B, [min(map(price, X)) for X in [A, B]]])
    reduced = []
    for clean in (False, True):
        reduced.append(
            [
                [z, [[price(p) for p in U], [price(p) for p in V]]]
                for (z, b, U), (_, _, V) in zip(
                    solve_all(1, 1, clean), solve_all(2, 1, clean), strict=True
                )
            ]
        )
    return dict(rows=result, one=reduced[0], probe=reduced[1])
