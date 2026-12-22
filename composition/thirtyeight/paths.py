from ..thirtyfour.routes import p, earlier
from functools import cache


def run(times, inputs):
    out = []
    for side in [0, 1]:
        frames = p.old.catalog()[side, 2]
        root = frames[0]["root"]

        @cache
        def finish(g, v, cost):
            rows = [p.continuation(side, n, g, v, cost)[1] for n in p.HORIZONS]
            return [max(x[0] for x in rows), rows]

        @cache
        def ask(g, v, cost):
            z = finish(g, v, cost)
            a = [[z[0], 0, [z]]]
            for m in range(1, 64):
                if m & g != m or m == g or not m & (g & -g):
                    continue
                q = [finish(h, v, p.old.plus(cost, p.UNIT)) for h in (m, g ^ m)]
                a.append([max(r[0] for r in q), m, q])
            return min(a, key=lambda x: x[0])

        @cache
        def wait(g, v, cost, perm, paid=False):
            ask = finish if paid else ask_first
            q = ask(g, v, cost)
            a = [[q[0], -1, q]]
            for x, u in frames[0]["charges"]:
                if x != v:
                    continue
                for cut, (_, label) in p.readings(side, (x, u), perm).items():
                    fee = p.old.plus(p.old.plus(cost, p.UNIT), p.meter(frames, (x, u)))
                    parts = [ask(q & g, u, fee) for q in cut if q & g]
                    a.append([max(h[0] for h in parts), u, label, cut, parts])
            return min(a, key=lambda x: x[0])

        ask_first = ask

        def flexible(g, v, cost, perm):
            z = wait(g, v, cost, perm)
            choices = [[z[0], 0, z]]
            for m in range(1, 64):
                if m & g != m or m == g or not m & (g & -g):
                    continue
                q = [
                    wait(h, v, p.old.plus(cost, p.UNIT), perm, True) for h in (m, g ^ m)
                ]
                choices.append([max(r[0] for r in q), m, q])
            return min(choices, key=lambda x: x[0])

        choices = [[], [], []]
        for a, v in frames[0]["charges"]:
            if a != root:
                continue
            fee = p.old.plus(p.UNIT, p.meter(frames, (a, v)))
            for perm in [tuple(range(6)), tuple(earlier("paths")["mirror"])]:
                for cut, (_, label) in p.readings(side, (a, v), perm).items():
                    for i, test in enumerate(
                        [
                            ask,
                            lambda g, v, c: wait(g, v, c, perm),
                            lambda g, v, c: flexible(g, v, c, perm),
                        ]
                    ):
                        parts = [test(g, v, fee) for g in cut]
                        choices[i].append(
                            [max(t[0] for t in parts), v, perm, label, cut, parts]
                        )

        @cache
        def start(g):
            options = [[finish(g, root, p.UNIT)[0], None]]
            for a, v in frames[0]["charges"]:
                if a != root:
                    continue
                fee = p.old.plus(p.old.plus(p.UNIT, p.UNIT), p.meter(frames, (a, v)))
                for perm in [tuple(range(6)), tuple(earlier("paths")["mirror"])]:
                    for cut, (_, label) in p.readings(side, (a, v), perm).items():
                        branches = [
                            wait(g & h, v, fee, perm, True) for h in cut if g & h
                        ]
                        options.append(
                            [
                                max(r[0] for r in branches),
                                [v, perm, cut, label, [r[:2] for r in branches]],
                            ]
                        )
            return min(options, key=lambda t: t[0])

        early = [
            [max(start(m)[0], start(63 ^ m)[0]), m, start(m), start(63 ^ m)]
            for m in range(1, 63, 2)
        ]
        out.append([[min(t, key=lambda z: z[0])[0] for t in choices], sorted(early)])
    return out
