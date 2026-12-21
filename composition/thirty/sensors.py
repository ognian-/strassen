"""Adaptive physical probes on both damaged counts and site exchange."""

from functools import cache
from itertools import product

from ..twentynine.signed import index, jets, m, w
from ..twentynine.sites import policy, r
from .common import earlier, old


def exchange():
    panel = earlier("recovery")
    rows = []
    for z, bills, sim in old("sites"):
        cases = [v["cases"][z - 1] for v in panel["panels"]]

        @cache
        def passes(g, i, s, late):
            fibres = {}
            for t in range(6):
                if z >> t & 1:
                    q = sum((x >> t & 1) << j for j, x in enumerate((i, *g)))
                    for a in [q, *[q ^ 1 << j for j in range(len(g) + 1)]]:
                        if a & 1 == s:
                            fibres[a] = fibres.get(a, 0) | 1 << t
            return all(
                r.bill(v, late)[0][0] <= cases[late]["target"] for v in fibres.values()
            )

        def solve(d):
            for total in range(2, sim[0]):
                for n in range(1, total):
                    for a, i in policy(n):
                        u = list(a)
                        u.remove(i)
                        result = []
                        for s in range(2):
                            ans = next(
                                (
                                    (b, j)
                                    for b, j in policy(total - n)
                                    if passes((*u, j), i, s, d)
                                    and passes(b, i, s, 1 - d)
                                ),
                                None,
                            )
                            if ans is None:
                                break
                            result.append(ans)
                        if len(result) == 2:
                            return [total, 2, d, a, i, result]
            return sim

        rows.append([z, bills, sim, *map(solve, (0, 1))])
    return rows


def damaged():
    _, trials = m.prepare()
    out = []
    for trial, report in zip(trials, old("signed")["reports"], strict=True):
        states, _, goals = trial[3]
        cover = index(goals)

        @cache
        def parts(mask):
            return [
                sum(1 << j for j, x in enumerate(states) if (x & mask).bit_count() == k)
                for k in range(mask.bit_count() + 1)
            ]

        for p, full, rows in report["faults"]:
            assert len(cover((1 << len(states)) - 1)) == len(full)
            for s, h, *_ in rows:
                assert parts(p)[s] == h

                def test(q):
                    # Neither reply damaged, first damaged, second damaged.
                    cuts = [
                        (
                            len(cover(h & g)),
                            len(cover(g & ~h)),
                            len(cover(h & ~g)),
                            len(cover(h | g)),
                        )
                        for g in parts(q)
                    ]
                    return max(a[-1] for a in cuts), q.bit_count(), q, cuts

                options = {a[0] for a in report["faults"]} | {
                    1 << j for j in range(max(states).bit_length())
                }
                best = min(map(test, options))
                out.append([p, s, len(full), *best])
    return out


def stream():
    choices = earlier("jets")["choices"]
    pts = []
    for i, entry in enumerate(choices):
        j = entry["j"]
        order = sorted(
            range(2), key=lambda t: w.terminal_reference(*entry["before"][t], j)
        )
        for d, t in enumerate(order):
            for x in entry["after"][t]:
                v = tuple(u for p in (2, 3) for u in jets.raw(tuple(x), j, p)[1:3])
                pts.append((v, i, d))

    def solve(label, cap):
        groups = {}
        for v, i, d in pts:
            key = tuple(x % p**cap for x, p in zip(v, (2, 2, 3, 3)))
            groups.setdefault(key, set()).add((i, d) if label else d)
        amb = [(k, sorted(v)) for k, v in groups.items() if len(v) > 1]
        if amb and cap < 8:
            return [len(amb), amb[0]]

        @cache
        def dp(sub, h):
            if len({frozenset(groups[x]) for x in sub}) <= 1:
                return (0, 0, -1)
            options = []
            for j, p in enumerate((2, 2, 3, 3)):
                if h[j] >= cap:
                    continue
                g = {}
                for x in sub:
                    g.setdefault(x[j] // p ** h[j] % p, []).append(x)
                costs = [
                    dp(tuple(u), h[:j] + (h[j] + 1,) + h[j + 1 :]) for u in g.values()
                ]
                options.append(
                    (
                        1 + max(t[0] for t in costs),
                        len(sub) + sum(t[1] for t in costs),
                        j,
                    )
                )
            return min(options)

        return [
            len(amb),
            amb[:1],
            [
                dp(tuple(x for x in groups if x[1] % 2 == s), (0, 1, 0, 0))
                for s in (0, 1)
            ],
        ]

    return [
        [label, cap, solve(label, cap)] for label, cap in product([0, 1], range(1, 9))
    ]


def run(times, inputs):
    return dict(exchange=exchange(), damaged=damaged(), jets=stream())
