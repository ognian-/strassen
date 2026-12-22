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
                40000 + 3 * j,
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
    from fractions import Fraction as F
    from .common import get as latest39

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
    training = []
    for fee in (0, 1, 4):

        def totals(rows, q, stay=False):
            return list(map(sum, zip(*(trial(r, q, fee, stay)[0] for r in rows))))

        cap = max(trial(r, None, fee)[0][-1] for r in train)
        options = []
        for q in menu + [None]:
            costs = [trial(r, q, fee)[0] for r in train]
            peak = max(t[-1] for t in costs)
            options.append((sum(map(sum, costs)), peak, q))
            if q:
                training.append(
                    [fee, [*q[:5], str(q[5]), q[6]], sum(map(sum, costs)), peak]
                )
        baseline = options[-1][0]
        candidates = [v for v in options if v[0] < baseline]
        least = min((v[1] for v in candidates), default=None)
        limits = {cap, 81964, least or cap}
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
    shared = []
    for date in (6, 9, 12, 15, 18):
        # Install both late thresholds together on the same stream.
        for u, v in combinations([q for q in menu if q[-1] == date], 2):
            if u[5] == v[5]:
                continue

            def pair(rows):
                out = []
                for r in rows:
                    x, y = trial(r, u, 0)[0], trial(r, v, 0)[0]
                    saving = r["training"] + 1
                    out.append(
                        [
                            x[-1] + y[-1],
                            saving,
                            sum(x) + sum(y) - 7 * r["training"] - min(7, 24 - date),
                        ]
                    )
                return out

            shared.append(
                [
                    date,
                    [*u[:5], str(u[5])],
                    [*v[:5], str(v[5])],
                    pair(train),
                    pair(fresh),
                ]
            )
    return dict(rows=fresh, results=result, training=training, shared=shared)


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

        from .common import get as latest39

        local = [r for r in latest39("windows") if r["degree"] == deg]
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
            guard = all(t[-1] <= 0 for t in before if t[2]) and any(
                t[2] for t in before
            )
            out.append(
                [deg, q, before, after, guard, [t for t in after if guard and t[2]]]
            )
    return out


def run(times, inputs):
    return dict(execution=execution(times), budgets=guarded(inputs))
