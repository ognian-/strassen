"""Paired interventions and independent checks of guarded traversal."""

import json
from itertools import combinations

from ..thirty.common import earlier, old
from ..twentynine.calendar import e
from ..twentynine.traversal import p
from ..thirtytwo.common import prev
from ..thirtythree.common import get
from ..thirtyseven.common import get as prior36


def execution(times):
    train = earlier("execution")["streams"] + old("calendar")["streams"]
    train += prev("policies")["execution"]["rows"]
    train += get("policies")["execution"]["rows"]
    from ..thirtyfour.common import get as control

    train += control("policies")["execution"]["rows"]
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
                41000 + 3 * j,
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

    def trial(r, q, fee, stay=False, audit=False):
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
        activated = changes = 0
        hits = []
        t = r["training"]
        costs = []
        k = 0
        post = []
        last = 0
        for i, (u, v, x, y, _) in enumerate(r["batches"]):
            start = t
            if i == date:
                t += 1
            if (
                k == i
                and hits
                and i - hits[-1] > 1
                and factor
                and i + factor * fee * r["training"] // max(1, last) >= 24
            ):
                k = 24
            if factor == 3 and k == i and i >= 18:
                k = 24
            if k == i:
                if hits and i - hits[-1] > 1:
                    t += fee * r["training"]
                t += u + v
                limit = late if i >= date else h
                if i >= date:
                    activated += 1
                    changes += int(active and (100 * v < h * u) != (100 * v < late * u))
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
        if audit:
            return [activated, changes]
        return costs, [int(i in hits) for i in r["switches"]], post

    from fractions import Fraction as F
    from ..forty.common import get as latest39

    # Freeze old trained schedules. Move the late threshold only
    # across observed strict comparisons on historical streams.
    candidates = {
        tuple(z[5]) for z in latest39("policies")["execution"]["results"] if z[5]
    }
    limits = sorted(
        {
            F(100 * v, u)
            for r in train
            for u, v, *_ in r["batches"]
            if u and 80 * u <= 100 * v <= 150 * u
        }
    )

    center = F(4775, 44)
    limits = sorted(
        [x for x in limits if x < center][-2:]
        + [center]
        + [x for x in limits if x > center][:2]
    )
    menu = [
        (a, b, c, h, f, lim, date)
        for a, b, c, h, f, _, _ in sorted(candidates)
        for lim in limits
        for date in (6, 9, 12, 15, 18)
    ]
    audits = []
    shared = []
    for q in menu:
        act = [trial(r, q, 0, audit=True) for r in train]
        audits.append([list(q[:5]) + [str(q[5]), q[6]], *map(sum, zip(*act))])
    for date in (6, 9, 12, 15, 18):
        for i, j in combinations(
            [i for i, q in enumerate(menu) if q[-1] == date and audits[i][1]], 2
        ):
            u, v = menu[i], menu[j]
            if u[5] == v[5]:
                continue

            def eval_pair(rows):
                a = []
                for r in rows:
                    x, y = trial(r, u, 0)[0], trial(r, v, 0)[0]
                    vals = [
                        p + q - r["training"] - int(h >= date)
                        for h, (p, q) in enumerate(zip(x, y), 17)
                    ]
                    a.append(vals)
                return max(t[-1] for t in a), sum(map(sum, a))

            shared.append([*eval_pair(train), i, j])
    peak, bill, i, j = min(shared)

    def score(r):
        x, y = [trial(r, menu[h], 0)[0] for h in (i, j)]
        return [
            x[-1] + y[-1] - r["training"] - 1,
            sum(x) + sum(y) - 7 * r["training"] - min(7, 24 - menu[i][-1]),
            *[trial(r, menu[h], 0, audit=True) for h in (i, j)],
            2 * sum(trial(r, None, 0)[0]),
        ]

    return dict(
        rows=fresh,
        audits=audits,
        trained=shared,
        choice=min(shared),
        held=list(map(score, fresh)),
    )


def guarded(inputs):
    history = (
        p.get("primes", p.XXV)["windows"]
        + p.get("primes", p.XXVI)["fresh"]
        + p.get("windows")
        + earlier("windows")
        + prev("windows")
        + get("windows")
    )
    out = []
    from ..thirtyfour.common import get as control

    history += control("windows")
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

        from ..forty.common import get as latest39

        from .common import get as latest40

        local = [
            r for r in latest39("windows") + latest40("windows") if r["degree"] == deg
        ]
        assert max(r["start"] for r in local) < min(r["start"] for r in fresh)
        for _, q, *_ in menu:

            def test(r):
                x, y = pair(r, q), pair(r, q, True)
                return [
                    r["start"],
                    price(r, q),
                    16 * price(r, q) <= r["limit"],
                    x,
                    y,
                    price(r, q) + max(x[-1], y[-1]),
                ]

            before, after = map(lambda z: list(map(test, z)), [local, fresh])
            thresholds = sorted(set(t[1] for t in before if t[2]))
            safe = [
                h
                for h in thresholds
                if all(t[-1] <= 0 for t in before if t[2] and t[1] <= h)
            ]
            guard = all(t[-1] <= 0 for t in before if t[2]) and any(
                t[2] for t in before
            )
            out.append(
                [
                    deg,
                    q,
                    before,
                    after,
                    guard,
                    [t for t in after if safe and t[1] <= max(safe) and t[2]],
                    safe,
                ]
            )
    return out


def run(times, inputs):
    return dict(execution=execution(times), budgets=guarded(inputs))
