"""One physical outward response, local batch, bit, conditional outward response."""

from ..thirtythree.recovery import earlier, old, r
from itertools import product, combinations_with_replacement
from functools import cache


def solve_all(bits):
    panel = earlier("recovery")

    @cache
    def answers(queries, t):
        word = sum(((u >> t) & 1) << i for i, u in enumerate(queries))
        return [(word, 0)] + [(word ^ (1 << i), 1) for i in range(len(queries))]

    out = []
    for z, bills, sim in old("sites"):
        cases = [v["cases"][z - 1] for v in panel["panels"]]

        @cache
        def ok(g, d):
            return not g or r.bill(g, d)[0][0] <= cases[d]["target"]

        def branch(a, x, batch, sep, d):
            data = {}
            for t in range(6):
                if not z >> t & 1:
                    continue
                first = int(x != (a >> t & 1))
                for w, k in answers(batch, t):
                    if sep or k + first <= 1:
                        data.setdefault(w, []).append((t, first if sep else first + k))
            for asks in combinations_with_replacement(r.BITS, 1 << bits):
                allowed = {}
                for w, pool in data.items():
                    choices = []
                    for sym, probe in enumerate(asks):
                        masks = [0, 0]
                        for t, k in pool:
                            for y, e in answers((probe,), t):
                                if k + e <= 1:
                                    masks[y] |= 1 << t
                        # The remote site can use w. The originating site
                        # can use x and sym, and sees only their union over w.
                        if all(ok(m, 1 - d) for m in masks):
                            choices.append((sym, masks))
                    if not choices:
                        break
                    allowed[w] = choices
                else:

                    def assign(todo, masks):
                        if not todo:
                            return []
                        w, *rest = todo
                        for sym, g in allowed[w]:
                            v = masks[:]
                            for y, m in enumerate(g):
                                v[2 * sym + y] |= m
                            if all(ok(m, d) for m in v):
                                h = assign(rest, v)
                                if h is not None:
                                    return [[w, sym], *h]

                    h = assign(list(allowed), [0] * (2 << bits))
                    if h is not None:
                        return [batch, asks, h]

        def solve(sep, d):
            for depth in range(sim[0] - 2):
                for a in r.BITS:
                    plans = []
                    for x in range(2):
                        v = next(
                            (
                                p
                                for b in combinations_with_replacement(r.BITS, depth)
                                if (p := branch(a, x, b, sep, d))
                            ),
                            None,
                        )
                        if not v:
                            break
                        plans.append(v)
                    if len(plans) == 2:
                        return [2 + bits + depth, a, plans]

        out.append([z, sim[0], [solve(s, d) for s, d in product([0, 1], repeat=2)]])
    assert len(out) == 63
    return out


def run(times, inputs):
    from .common import past

    old = past(34, "recovery")
    out = solve_all(2)
    result = []
    for (z, b, A), (_, _, B) in zip(old, out, strict=True):

        def price(t):
            return t[0] if t else 999

        # Original one-bit branch, optional extra symbol after a flag,
        # and a control that can spend that bit even without an omission.
        def costs(i):
            return [min(map(price, A[i : i + 2])), min(map(price, B[i : i + 2]))]

        result.append([z, b, B, [costs(i) for i in [0, 2]]])
    return result
