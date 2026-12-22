"""Paired interventions and independent checks of guarded traversal."""

import json
from itertools import product

from ..thirty.common import earlier, old
from ..twentynine.calendar import e
from ..twentynine.traversal import fit, p
from ..thirtytwo.common import prev
from .common import get


def execution(times, extended=False):
    train = earlier("execution")["streams"] + old("calendar")["streams"]
    train += prev("policies")["execution"]["rows"]
    train += get("policies")["execution"]["rows"]
    if extended:
        from ..thirtyfour.common import get as control

        train += control("policies")["execution"]["rows"]
    if extended >= 2:
        from ..thirtyfive.common import get as latest

        train += latest("policies")["execution"]["rows"]
    table = e.get("calibration", e.x.ARCHIVE)
    g, roots, _ = e.x.graph()
    seen = set()
    fresh = []
    for j, r in enumerate(old("calendar")["streams"]):
        a, b, _ = r["groups"]
        fresh.append(
            e.stream(
                (
                    36000
                    if extended == 3
                    else 35000
                    if extended >= 2
                    else 34000
                    if extended
                    else 33000
                )
                + 3 * j,
                a,
                b,
                r["width"],
                g,
                roots,
                table,
                seen,
                times.setdefault(j, {}),
            )
        )

    assert len(fresh) == 24

    def trial(r, q, fee, stay=False):
        if q is None:
            prefix = 0
            totals = []
            post = []
            for j, (_, _, x, _, _) in enumerate(r["batches"]):
                prefix += x
                if j >= 17:
                    totals.append(prefix)
                if j in r["switches"]:
                    post.append(x)
            return totals, [], post
        a, b, c, h, factor = q
        active = False
        hits = []
        t = r["training"]
        costs = []
        k = 0
        post = []
        last = 0
        for i, (u, v, x, y, _) in enumerate(r["batches"]):
            start = t
            if (
                k == i
                and hits
                and i - hits[-1] > 1
                and factor
                and i + factor * fee * r["training"] // max(1, last) >= 24
            ):
                k = 24
            if extended and factor == 3 and k == i and i >= 18:
                k = 24
            if k == i:
                if hits and i - hits[-1] > 1:
                    t += fee * r["training"]
                t += u + v
                last = max(0, u - v)
                flag = 100 * v < (h if active else c) * u
                k += a if flag else b
                active = flag
                hits.append(i)
            t += y if active and not stay else x
            if i in r["switches"]:
                post.append(t - start)
            if i >= 17:
                costs.append(t)
        return costs, [int(i in hits) for i in r["switches"]], post

    result = []
    menu = list(product([1, 2, 4, 8, 24], [1, 2, 4, 8, 24], [70, 90, 100, 110, 130]))
    menu = [
        (*q, h)
        for q in menu
        for h in [90, 100, 110, 130, 150]
        if q[0] != q[1] and h > q[2]
    ]
    menu = [(*q, f) for q in menu for f in (0, 1, 2)]
    if extended:
        menu.extend([(*t[:4], 3) for t in menu if not t[-1]])
    for fee in (0, 1, 4):

        def totals(rows, q, stay=False):
            return list(map(sum, zip(*(trial(r, q, fee, stay)[0] for r in rows))))

        if extended:
            cap = max(trial(r, None, fee)[0][-1] for r in train)
            options = []
            for q in menu + [None]:
                costs = [trial(r, q, fee)[0] for r in train]
                peak = max(t[-1] for t in costs)
                if extended >= 2 or peak <= cap:
                    options.append((sum(map(sum, costs)), peak, q))
            if extended >= 2:
                baseline = options[-1][0]
                candidates = [v for v in options if v[0] < baseline]
                least = min((v[1] for v in candidates), default=None)
                limits = {cap, 81964, least or cap}
                if extended == 3:
                    limits.add(85612)
                    limits.update(t[1] for t in options if 81964 < t[1] < 85612)
                for limit in sorted(limits):
                    bill, worst, q = min(
                        (v for v in options if v[1] <= limit),
                        default=(None, None, None),
                    )
                    result.append(
                        [
                            fee,
                            limit,
                            least,
                            bill,
                            worst,
                            q,
                            totals(fresh, q),
                            max(trial(r, q, fee)[0][-1] for r in fresh),
                            baseline,
                            totals(fresh, None),
                        ]
                    )
                continue
            for family in [0, 1, 3, None]:
                selected = [
                    v
                    for v in options
                    if (
                        v[-1] is None
                        if family is None
                        else v[-1] and v[-1][-1] == family
                    )
                ]
                if not selected:
                    continue
                bill, worst, q = min(selected)
                result.append(
                    [
                        fee,
                        family,
                        bill,
                        worst,
                        cap,
                        q,
                        totals(fresh, q),
                        max(trial(r, q, fee)[0][-1] for r in fresh),
                    ]
                )
            continue
        costs = {q: totals(train, q) for q in menu}
        for target in (sum, max):
            q = min(menu, key=lambda q: target(costs[q]))
            reference = next(
                r[2]
                for r in get("policies")["execution"]["results"]
                if r[:2] == [fee, target.__name__]
            )
            choose = target(costs[q]) < target(totals(train, None))
            result.append(
                [
                    fee,
                    target.__name__,
                    q,
                    totals(fresh, q),
                    totals(fresh, q, True),
                    reference,
                    totals(fresh, reference),
                    [trial(r, q, fee)[2] for r in fresh],
                    max(max(trial(r, q, fee)[0]) for r in fresh),
                    [
                        [sum(t[0:2]) + t[2], sum(t[0:2]) + t[3]]
                        for r in fresh
                        for j, t in enumerate(r["batches"])
                        if j in r["switches"]
                    ],
                    [trial(r, q, fee)[1] for r in fresh],
                    choose,
                    totals(fresh, None),
                    max(max(trial(r, None, fee)[0]) for r in fresh),
                    [trial(r, None, fee)[2] for r in fresh],
                ]
            )
    return dict(rows=fresh, results=result)


def guarded(inputs, extended=False):
    history = (
        p.get("primes", p.XXV)["windows"]
        + p.get("primes", p.XXVI)["fresh"]
        + p.get("windows")
        + earlier("windows")
        + prev("windows")
        + get("windows")
    )
    out = []
    if extended:
        from ..thirtyfour.common import get as control

        history += control("windows")
    if extended >= 2:
        from ..thirtyfive.common import get as latest

        history += latest("windows")
    with p.TemporaryDirectory() as d:
        exe = p.build(d, "primes", p.HERE)
        for deg in (4, 5):
            train = [r for r in history if r["degree"] == deg]
            fresh = [
                r
                for r in json.loads((inputs / "windows.json").read_text())
                if r["degree"] == deg
            ]
            assert len({r["start"] for r in train + fresh}) == len(train + fresh)
            first, check = train[::2], train[1::2]
            menu = fit(p.train(first, exe, 1))

            if extended >= 2:
                menu = [
                    ((x, y, (*q[:2], max(1, q[2] - 1), *q[3:])), w, n)
                    for (x, y, q), w, n in menu
                ]

            def pair(r, q, switch=False):
                a = p.replay(r, q)
                b = p.replay(r, q[:3] if switch else (q[0], q[0], q[2]))
                traj = []
                for x in (a, b):
                    traj.append(
                        [
                            next(
                                got
                                for t, got, *_ in reversed(x["points"])
                                if t <= r["limit"] * h // 8
                            )
                            for h in (6, 7, 8)
                        ]
                    )
                return [
                    a["hits"],
                    a["change"],
                    [u - v for u, v in zip(*traj)],
                    a["worst"] - b["worst"],
                    a["area"] - b["area"],
                ]

            for (cost, area, q), stay, n in menu:
                valid = [pair(r, q) for r in check]

                def dominates(rows):
                    return all(
                        min(z) >= 0 and d <= 0 and t <= 0 for h, c, z, d, t in rows
                    ) and any(max(z) > 0 for h, c, z, d, t in rows)

                always = [pair(r, q, True) for r in check]
                go = dominates(valid) and dominates(always)
                trials = [[r["start"], pair(r, q), pair(r, q, True)] for r in fresh]
                if extended:
                    verdict = [
                        all(
                            min(v[i][2][j] for i in [0, 1]) >= 0
                            for v in zip(valid, always)
                        )
                        and all(
                            any(v[2][j] > 0 for v in batch) for batch in [valid, always]
                        )
                        for j in range(3)
                    ]
                    if extended == 3:
                        safe = all(v[-1] <= 0 for v in valid + always)
                        out.append(
                            [
                                deg,
                                q,
                                verdict,
                                trials,
                                safe,
                                [safe and x for x in verdict],
                                [deg == 4 and safe and x for x in verdict],
                                valid,
                                always,
                            ]
                        )
                    else:
                        out.append([deg, q, verdict, trials])
                else:
                    out.append([deg, q, valid, always, go, trials])
    return out


def run(times, inputs):
    return dict(traversal=guarded(inputs), execution=execution(times))
