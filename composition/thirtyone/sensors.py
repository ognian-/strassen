"""Adaptive physical probes on both damaged counts and site exchange."""

from functools import cache

from ..thirty.common import earlier, old
from ..twentynine.signed import index, jets, m, w
from ..twentynine.sites import policy, r
from .common import old as previous


def exchange():
    panel = earlier("recovery")
    rows = []
    for z, bills, sim in old("sites"):
        cases = [v["cases"][z - 1] for v in panel["panels"]]

        @cache
        def passes(g, i, s, late, reply=None):
            fibres = {}
            for t in range(6):
                if z >> t & 1:
                    q = sum((x >> t & 1) << j for j, x in enumerate((i, *g)))
                    for a in [q, *[q ^ 1 << j for j in range(len(g) + 1)]]:
                        if a & 1 == s and (reply is None or (a >> len(g) & 1) == reply):
                            fibres[a] = fibres.get(a, 0) | 1 << t
            return all(
                r.bill(v, late)[0][0] <= cases[late]["target"] for v in fibres.values()
            )

        def solve(d):
            for total in range(2, sim[0]):
                for n in range(1, total):
                    for a, i in policy(n - 1) if n > 1 else ():
                        # n includes the last local probe (chosen after
                        # seeing the return bit), so reserve it now.
                        if n < 2:
                            continue
                        u = list(a)
                        u.remove(i)
                        result = []
                        for s in range(2):
                            for b, j in policy(total - n):
                                if not passes(b, i, s, 1 - d):
                                    continue
                                last = [
                                    next(
                                        (
                                            x
                                            for x in r.BITS
                                            if passes((*u, x, j), i, s, d, h)
                                        ),
                                        None,
                                    )
                                    for h in range(2)
                                ]
                                if None not in last:
                                    result.append([b, j, last])
                                    break
                            else:
                                break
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

                all_masks = range(1, 2 * trial[3][1])

                def price(q):
                    return max(len(cover(h | g)) for g in parts(q)), q.bit_count(), q

                worst, k, q = min(map(price, all_masks))
                best = test(q)
                assert best[0] == worst
                adaptive = []
                for g in parts(q):
                    if len(cover(g | h)) <= 1:
                        adaptive.append([len(cover(g | h)), 0, 0])
                        continue
                    a, b = h & g, h ^ g

                    def third(z):
                        return (
                            max(len(cover(a | (b & f))) for f in parts(z)),
                            z.bit_count(),
                            z,
                        )

                    adaptive.append(min(map(third, all_masks)))
                out.append(
                    [p, s, len(full), *best, max(t[0] for t in adaptive), adaptive]
                )
        cover.cache_clear()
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
                exact = [jets.exact(tuple(x), j, p) for p in (2, 3)]
                pts.append(
                    (
                        v,
                        i,
                        d,
                        tuple(str(a) for col in exact for a in col[1:3]),
                        tuple(str(col[3]) if len(col) > 3 else "0" for col in exact),
                    )
                )

    answer = []
    for limit in (8, 0):
        for label in (0, 1):
            groups = {}
            for v, i, d, exact, tail in pts:
                key = (
                    tuple(str(x % p**limit) for x, p in zip(v, (2, 2, 3, 3)))
                    if limit
                    else exact
                )
                groups.setdefault(key, []).append((i, d, tail))
            rows = []
            for key, sub in groups.items():

                def labels(g):
                    return {(i, d) if label else d for i, d, _ in g}

                if len(labels(sub)) <= 1:
                    continue
                choices = []
                for col in (0, 1):
                    by = {}
                    for row in sub:
                        by.setdefault(row[2][col], []).append(row)
                    choices.append(sum(len(labels(g)) > 1 for g in by.values()))
                rows.append([key, sub, choices])
            answer.append(
                [limit, label, len(rows), sum(min(row[-1]) == 0 for row in rows), rows]
            )
    return answer


def run(times, inputs):
    panel = previous("sensors")
    x = exchange()
    y = damaged()
    assert len(y) == 407
    assert all(
        r[3] <= z[3] and r[7] <= r[3] for r, z in zip(y, panel["damaged"], strict=True)
    )
    return dict(exchange=x, damaged=y, jets=stream())
