"""Paired interventions and independent checks of guarded traversal."""

import json
from itertools import product

from ..thirty.common import earlier, old
from ..twentynine.calendar import e
from ..twentynine.traversal import p
from ..thirtytwo.common import prev
from ..thirtythree.common import get
from ..thirtyseven.common import get as prior36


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
                    39000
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
        a, b, c, h, factor, late, date = q
        active = False
        hits = []
        t = r["training"] + 0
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
                if late != h and i >= date and not any(j >= date for j in hits):
                    t += 1
                limit = late if i >= date else h
                if active and c * u <= 100 * v < limit * u:
                    t += 1
                last = max(0, u - v)
                flag = 100 * v < (limit if active else c) * u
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
    menu = [q for q in menu if q[4] in (0, 3)] + [
        (a, b, c, h, f)
        for a, b in [(4, 8), (8, 4), (1, 8), (8, 1), (24, 1), (1, 24)]
        for c in range(80, 121, 5)
        for h in (125, 135, 150)
        for f in (0, 3)
    ]
    menu = [
        (*q, z)
        for q in sorted(set(menu))
        for z in sorted({q[3], 110, 135, 150})
        if z > q[2]
    ]
    from fractions import Fraction as F
    from .common import get as control38

    # Freeze old trained schedules. Move the late threshold only
    # across observed strict comparisons on historical streams.
    candidates = {
        tuple(z[5]) for z in control38("policies")["execution"]["results"] if z[5]
    }
    limits = sorted(
        {
            F(100 * v, u)
            for r in train
            for u, v, *_ in r["batches"]
            if u and 80 * u <= 100 * v <= 150 * u
        }
    )
    menu = [(*q, j) for q in menu for j in (12,)]
    for a, b, c, h, f, oldlimit in sorted(candidates):
        for lim in limits:
            if lim > c:
                for date in (6, 9, 12, 15, 18):
                    menu.append((a, b, c, h, f, lim, date))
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
                            [*q[:5], str(q[5]), q[6]] if q else None,
                            totals(fresh, q),
                            max(trial(r, q, fee)[0][-1] for r in fresh),
                            baseline,
                            totals(fresh, None),
                        ]
                    )
                continue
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
    for deg in (4, 5):
        train = [r for r in history if r["degree"] == deg]
        fresh = [
            r
            for r in json.loads((inputs / "windows.json").read_text())
            if r["degree"] == deg
        ]
        assert len({r["start"] for r in train + fresh}) == len(train + fresh)
        first, check = train[::2], train[1::2]
        menu = [r for r in prior36("policies")["budgets"] if r[0] == deg]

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

        def price(r, q):
            seq = p.menu(r)[q[0]][: q[2]]
            charges = {v: c for v, c, h in r["prices"]}
            return sum(charges[v] for v in seq)

        for _, q, verdict, _, safe, decision, _, valid, always in menu:
            assert len(valid) == len(check)
            assert valid == [pair(r, q) for r in check]
            assert always == [pair(r, q, True) for r in check]
            first = next(
                (
                    r["start"]
                    for r, x, y in zip(check, valid, always)
                    if max(x[-1], y[-1]) > 0
                ),
                None,
            )
            # Compare the first sixteenth of the acquisition budget with the degree gate.
            trials = [
                [
                    r["start"],
                    price(r, q),
                    16 * price(r, q) <= r["limit"],
                    deg == 4,
                    pair(r, q),
                    pair(r, q, True),
                ]
                for r in fresh
            ]
            capped = [t for t in trials if t[2] and first is None]
            out.append(
                [
                    deg,
                    q,
                    first,
                    [
                        decision,
                        [
                            [r["start"], x[-1], y[-1], 16 * price(r, q) <= r["limit"]]
                            for r, x, y in zip(check, valid, always)
                        ],
                    ],
                    trials,
                    len(capped),
                    sum(t[1] + max(0, t[-2][-1], t[-1][-1]) for t in capped),
                ]
            )
    return out


def run(times, inputs):
    return dict(execution=execution(times, 3), budgets=guarded(inputs, 3))
