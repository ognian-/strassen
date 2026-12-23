"""Paired interventions and independent checks of guarded traversal."""

import json

from ..thirty.common import earlier, old
from ..twentynine.calendar import e
from ..twentynine.traversal import p
from ..thirtytwo.common import prev
from ..thirtythree.common import get
from ..thirtyseven.common import get as prior36


def execution(times, seed=43000, *, stride=3):
    table = e.get("calibration", e.x.ARCHIVE)
    g, roots, _ = e.x.graph()
    seen = set()
    fresh = []
    for j, r in enumerate(old("calendar")["streams"]):
        a, b, _ = r["groups"]
        fresh.append(
            e.stream(
                seed + stride * j,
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

    def trial(r, q, fee, single=False, audit=False):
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
                if (
                    active
                    and not (single and i >= date)
                    and c * u <= 100 * v < limit * u
                ):
                    t += 1
                last = max(0, u - v)
                flag = 100 * v < (limit if active or (single and i >= date) else c) * u
                k += a if flag else b
                active = flag
                hits.append(i)
            t += y if active else x
            if i in r["switches"]:
                post.append(t - start)
            if i >= 17:
                costs.append(t)
        if audit:
            return [activated, changes]
        return costs, [int(i in hits) for i in r["switches"]], post

    from fractions import Fraction as F

    from ..fortytwo.common import get as previous

    base = previous("policies")["execution"]
    menu = []
    for j in base["choice"][2:]:
        q = base["audits"][j][0]
        menu.append((*q[:5], F(q[5]), q[6]))

    from .common import get as control

    train = control("policies")["execution"]["rows"]
    assert sum(sum(t[2]) for t in control("policies")["execution"]["held"]) < sum(
        sum(t[1]) for t in control("policies")["execution"]["held"]
    )

    def bill(r, date):
        q = (*menu[1][:-1], date)
        return [
            2 * t - r["training"] - int(i >= date)
            for i, t in enumerate(trial(r, q, 0, True)[0], 17)
        ]

    grid = range(6, 19)

    def score(r):
        return [sum(bill(r, d)) for d in grid]

    def pick(values):
        return min(range(len(values)), key=lambda i: (values[i], abs(grid[i] - 15)))

    scores = list(map(score, train))
    mean = [sum(t) for t in zip(*scores)]
    trials = []
    for h in sorted({r["batches"][0][0] for r in train}):
        rows = [
            [z for r, z in zip(train, scores) if (r["batches"][0][0] <= h) == j]
            for j in (0, 1)
        ]
        if all(rows):
            costs = [[sum(t) for t in zip(*group)] for group in rows]
            trials.append([sum(map(min, costs)), h, [grid[pick(t)] for t in costs]])
    _, h, ds = min(trials)
    held = []
    for r in fresh:
        d = ds[int(r["batches"][0][0] <= h)]
        z = score(r)
        held.append(
            [
                r["seed"],
                r["batches"][0][0],
                d,
                z[grid.index(d)],
                z[grid.index(15)],
                z[pick(mean)],
                min(z),
                [x - y for x, y in zip(bill(r, d), bill(r, 15))],
                z,
            ]
        )
    return dict(
        rows=fresh,
        dates=list(grid),
        fixed=[grid[pick(mean)], mean],
        splits=trials,
        held=held,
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

        from .common import get as latest42

        from ..fortytwo.common import get as previous

        local = [
            r for r in previous("windows") + latest42("windows") if r["degree"] == deg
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
                    max(x[-1], y[-1]),
                ]

            before, after = map(lambda z: list(map(test, z)), [local, fresh])
            # A window is a whole evaluation unit, including its non-activations.
            good = [
                all(t[-1] < 0 for t in before if t[2] and t[1] <= h)
                and any(t[2] and t[1] <= h for t in before)
                for h in sorted({t[1] for t in before})
            ]
            cap = max(
                (h for h, z in zip(sorted({t[1] for t in before}), good) if z),
                default=-1,
            )
            passed = all(t[2] and t[-1] < 0 for t in before)
            out.append(
                [
                    deg,
                    q,
                    before,
                    after,
                    cap,
                    passed,
                    [t for t in after if passed and t[2] and t[1] <= cap],
                ]
            )
    return out


def run(times, inputs):
    return dict(execution=execution(times), budgets=guarded(inputs))
