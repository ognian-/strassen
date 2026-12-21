"""Adaptive physical probes on both damaged counts and site exchange."""

from functools import cache

from ..thirty.common import earlier, old
from ..twentynine.signed import index, jets, m, w
from ..twentynine.sites import r


def exchange():
    from ..twentynine.sites import groups

    panel = earlier("recovery")
    out = []
    for z, bills, sim in old("sites"):
        cases = [v["cases"][z - 1] for v in panel["panels"]]

        @cache
        def good(g, d):
            return not g or r.bill(g, d)[0][0] <= cases[d]["target"]

        def observations(u, t):
            actual = sum((x >> t & 1) << j for j, x in enumerate(u))
            yield actual, 0
            for j in range(len(u)):
                yield actual ^ (1 << j), 1

        def solve(d, separate):
            # Two bits allow an arbitrary choice of one of three probes
            # for each second-site transcript. Charge the extra symbol.
            for total in range(4, sim[0] + 1):
                for n in range(2, total - 1):
                    for u in groups(n - 2) if n > 2 else [()]:
                        for i in r.BITS:
                            plans = []
                            for s in (0, 1):
                                for b in sorted(set(groups(total - n - 1))):
                                    hist = {}
                                    for t in range(6):
                                        if not z >> t & 1:
                                            continue
                                        e = int(i >> t & 1 != s)
                                        for q, f in observations(b, t):
                                            if separate or e + f <= 1:
                                                hist.setdefault(q, []).append(
                                                    (t, e + (0 if separate else f))
                                                )
                                    tests = []
                                    for q, vals in sorted(hist.items()):
                                        if not good(
                                            sum(1 << t for t, e in vals), 1 - d
                                        ):
                                            break
                                        for x in r.BITS:
                                            G = {}
                                            for t, e in vals:
                                                for reply, h in observations(
                                                    (*u, x), t
                                                ):
                                                    if e + h <= 1:
                                                        G[reply] = (
                                                            G.get(reply, 0) | 1 << t
                                                        )
                                            if all(good(g, d) for g in G.values()):
                                                tests.append([q, x])
                                                break
                                        else:
                                            break
                                    else:
                                        plans.append([b, tests])
                                        break
                                else:
                                    break
                            if len(plans) == 2:
                                return [total, i, u, plans]

        out.append(
            [z, sim[0], [solve(d, separate) for separate in range(2) for d in range(2)]]
        )
    return out


def damaged():
    _, trials = m.prepare()
    out = []
    from .common import prev

    refs = iter(prev("sensors")["damaged"])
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

                all_masks = range(1, 2 * trial[3][1])

                def price(q):
                    return max(len(cover(h | g)) for g in parts(q)), q.bit_count(), q

                ref = next(refs)
                assert [p, s] == ref[:2]
                minimax = ref[3]
                ties = [u for u in all_masks if price(u)[0] == minimax]
                optimum = [ref[7], ref[4], ref[5], ref[8]]

                @cache
                def third(a, b, cap):
                    if len(cover(a)) > cap:
                        return None
                    if len(cover(a | b)) <= cap:
                        return 0
                    for z in all_masks:
                        if all(len(cover(a | (b & f))) <= cap for f in parts(z)):
                            return z

                while optimum[0] > 1:
                    cap = optimum[0] - 1
                    for u in sorted(ties, key=int.bit_count):
                        plan = []
                        for g in sorted(parts(u), key=lambda v: -len(cover(v | h))):
                            a, b = h & g, h ^ g
                            z = third(a, b, cap)
                            if z is None:
                                break
                            plan.append([g, z])
                        else:
                            optimum = [cap, u.bit_count(), u, plan]
                            break
                    else:
                        break
                out.append([p, s, minimax, len(ties), ref[7], optimum])
        cover.cache_clear()
    return out


def stream():
    choices = earlier("jets")["choices"]
    pts = []
    groups_by_pair = {}
    for i, entry in enumerate(choices):
        j = entry["j"]
        order = sorted(
            range(2), key=lambda t: w.terminal_reference(*entry["before"][t], j)
        )
        for d, t in enumerate(order):
            for x in entry["after"][t]:
                v = tuple(u for p in (2, 3) for u in jets.raw(tuple(x), j, p)[1:3])
                exact = [jets.exact(tuple(x), j, p) for p in (2, 3)]
                key = tuple(str(a) for col in exact for a in col[1:3])
                address = j, tuple(sorted(x))
                assert groups_by_pair.setdefault(key, address) == address
                pts.append(
                    (
                        v,
                        i,
                        d,
                        tuple(str(a) for col in exact for a in col[1:3]),
                        tuple(tuple(str(x) for x in col) for col in exact),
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
                assert len({tail for _, _, tail in sub}) == 1
                rows.append(
                    [
                        key,
                        sub,
                        choices,
                        groups_by_pair[tuple(x for col in sub[0][2] for x in col[1:3])],
                    ]
                )
            answer.append(
                [limit, label, len(rows), sum(min(row[2]) == 0 for row in rows), rows]
            )
    return answer


def run(times, inputs):
    return dict(exchange=exchange(), damaged=damaged(), jets=stream())
