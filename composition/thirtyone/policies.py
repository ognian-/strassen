"""Paired interventions and independent checks of guarded traversal."""

import json
from itertools import product

from ..thirty.common import earlier, old
from ..twentynine.calendar import e
from ..twentynine.traversal import fit, p
from .common import old as prior


def execution(times):
    train = earlier("execution")["streams"] + old("calendar")["streams"]
    table = e.get("calibration", e.x.ARCHIVE)
    g, roots, _ = e.x.graph()
    seen = set()
    fresh = []
    for j, r in enumerate(old("calendar")["streams"]):
        a, b, _ = r["groups"]
        fresh.append(
            e.stream(
                31000 + 3 * j,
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

    def trial(r, q, fee, stay=False):
        a, b, c, h = q
        active = False
        hits = []
        t = r["training"]
        costs = []
        k = 0
        for i, (u, v, x, y, _) in enumerate(r["batches"]):
            if k == i:
                if hits and i - hits[-1] > 1:
                    t += fee * r["training"]
                t += u + v
                flag = 100 * v < (h if active else c) * u
                k += a if flag else b
                active = flag
                hits.append(i)
            t += y if active and not stay else x
            if i >= 17:
                costs.append(t)
        return costs, [int(i in hits) for i in r["switches"]]

    result = []
    menu = list(product([1, 2, 4, 8, 24], [1, 2, 4, 8, 24], [70, 90, 100, 110, 130]))
    menu = [
        (*q, h)
        for q in menu
        for h in [90, 100, 110, 130, 150]
        if q[0] != q[1] and h > q[2]
    ]
    for fee in (0, 1, 4):

        def totals(rows, q, stay=False):
            return list(map(sum, zip(*(trial(r, q, fee, stay)[0] for r in rows))))

        costs = {q: totals(train, q) for q in menu}
        for target in (sum, max):
            q = min(menu, key=lambda q: target(costs[q]))
            prev = next(
                r[2]
                for r in prior("policies")["execution"]["results"]
                if r[:2] == [fee, target.__name__]
            )
            prev = (*prev, prev[2])
            result.append(
                [
                    fee,
                    target.__name__,
                    q,
                    totals(fresh, q),
                    totals(fresh, q, True),
                    prev,
                    totals(fresh, prev),
                    [
                        [sum(t[0:2]) + t[2], sum(t[0:2]) + t[3]]
                        for r in fresh
                        for j, t in enumerate(r["batches"])
                        if j in r["switches"]
                    ],
                    [trial(r, q, fee)[1] for r in fresh],
                ]
            )
    return dict(rows=fresh, results=result)


def guarded(inputs):
    history = (
        p.get("primes", p.XXV)["windows"]
        + p.get("primes", p.XXVI)["fresh"]
        + p.get("windows")
        + earlier("windows")
    )
    out = []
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

            def pair(r, q):
                a = p.replay(r, q)
                b = p.replay(r, (q[0], q[0], q[2]))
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
                # Require strict yield gain somewhere, no losses, and
                # no worse regret on every affected validation window.
                go = (
                    len({v[0] <= q[3] for v in valid}) == 2
                    and any(v[1] for v in valid)
                    and all(
                        min(z) >= 0 and max(z) > 0 and d <= 0 and t <= 0
                        for h, c, z, d, t in valid
                        if c
                    )
                )
                out.append(
                    [deg, q, valid, go, [pair(r, q if go else stay[2]) for r in fresh]]
                )
    return out


def run(times, inputs):
    return dict(traversal=guarded(inputs), execution=execution(times))
