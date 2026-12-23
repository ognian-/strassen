"""One physical outward response, local batch, bit, conditional outward response."""

from functools import cache
from itertools import combinations_with_replacement

from ..thirtythree.recovery import earlier, old, r


def solve_all(bits, limit=4, clean=True, installed=None, cores=False, extra=()):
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
        if not any(
            z == x or z ^ x and (z ^ x).bit_count() == 1 for x in (26, 27, 30, 31)
        ):
            continue

        @cache
        def ok(g, d):
            return all(
                not g & u
                or r.bill(g & u, d)[0][0]
                <= panel["panels"][d]["cases"][u - 1]["target"]
                for u in [z, small]
            )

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
                    replacement = branch(
                        a,
                        x,
                        batch,
                        d,
                        True,
                        False,
                        2 if isinstance(installed, tuple) else 1,
                    )
                if replacement is None:
                    return
            for asks in combinations_with_replacement(
                [0]
                if shorten
                else (list(installed) if isinstance(installed, tuple) else [installed])
                if flagged and installed is not None
                else r.BITS,
                width if flagged else 1 << width,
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
            if cores:
                from itertools import combinations

                # A longer batch can ignore extra coordinates even with
                # one fault. Restrict each first reply independently.
                depth = sim[0] + 1
                losses = []
                for a in r.BITS:
                    lost = [
                        x
                        for x in range(3)
                        if not any(
                            branch(a, x, b, d, width=bits + int(x in extra))
                            for b in combinations_with_replacement(r.BITS, depth)
                        )
                    ]
                    losses.append([a, lost])
                core = next(
                    (
                        xs
                        for n in range(1, 4)
                        for xs in combinations(range(3), n)
                        if all(set(xs) & set(lost) for _, lost in losses)
                    ),
                    None,
                )
                return [depth, losses, core]
            for depth in range(sim[0] + 2):
                for a in r.BITS:
                    plans = []
                    for x in range(3):
                        v = next(
                            (
                                p
                                for b in combinations_with_replacement(r.BITS, depth)
                                if (
                                    p := branch(
                                        a, x, b, d, width=bits + int(x in extra)
                                    )
                                )
                            ),
                            None,
                        )
                        if not v:
                            break
                        plans.append(v)
                    if len(plans) == 3:
                        return [2 + bits + depth + int(bool(extra)), a, plans]

        for j in range(6):
            small = z ^ (1 << j)
            if small > z or not small or not {small, z} & {26, 27, 30, 31}:
                continue
            if z - small != 32 or small not in (26, 27, 30, 31):
                continue
            ok.cache_clear()
            out.append([small, z, [solve(d) for d in [0, 1]]])
    return out


def run(times, inputs):
    # The extra bit is received only on the indicated first replies.
    from itertools import combinations

    out = []
    for extra in [(0,), (1,), (0, 1), (0, 1, 2)]:
        for pair in combinations(r.BITS, 2):
            out.append([extra, pair, solve_all(1, 1, True, pair, extra=extra)])
    return out
