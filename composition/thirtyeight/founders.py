"""Reprice fixed A18 rankings at equal join ceilings and vary the tie order."""

from ..thirtytwo.larch import R, read
from random import Random
from collections import defaultdict, Counter
from hashlib import sha256


def panel(family):
    folder = R / "larch3-A18-B18.gDtsiCTc/founder"
    digests = {}

    def table(name):
        p = folder / f"{name}.tsv"
        digests[name] = sha256(p.read_bytes()).hexdigest()
        return list(read(p))

    def address(r):
        return tuple(r[k] for k in ("m", "d", "x"))

    ids = {address(r): int(r["id"]) for r in table("dictionary")}
    training = defaultdict(list)
    for r in table("training"):
        training[r["lineage"]].append((int(r["step"]), ids[address(r)], int(r["gain"])))
    scores = [Counter() for _ in range(4)]
    for name, g in sorted(training.items()):
        g.sort()
        perm = list(range(len(g)))
        Random(name).shuffle(perm)
        for t, i, v in g:
            assert 0 <= t < len(g)
            for s, k in zip(scores, [None, t, len(g) - 1 - t, perm[t]]):
                s[i] += v * (1 if k is None else 1 + min(2, 3 * k // len(g)))
    menus = defaultdict(dict)
    fresh = sorted(
        {
            address(r)
            for r in table("prices")
            if r["family"] == family
            and address(r) not in ids
            and r["lineage"].endswith("-de-novo")
        }
    )
    base = max(ids.values()) + 1
    ids.update({x: base + i for i, x in enumerate(fresh)})
    for r in table("prices"):
        if r["family"] == family and r["lineage"].endswith("-de-novo"):
            menus[r["lineage"]][ids[address(r)]] = r
    assert not set(training) & set(menus) and len(menus) == 30
    # Use prices only for retrospective scoring of the frozen ranking.
    orders = {
        name: [sorted(g, key=lambda i: (-s[i], i)) for s in scores]
        for name, g in menus.items()
    }
    truth = defaultdict(list)
    for r in table("events"):
        if int(r["step"]) < 5:
            truth[r["lineage"]].append(int(r["id"]))
    out = []
    for name, seq in sorted(orders.items()):
        Y = truth[name]
        assert len(Y) == 5
        trials = []
        for ranking in seq:
            row = []
            for n in [1, 5]:
                ids0 = ranking[:n]
                docs = [menus[name][i] for i in ids0]
                row.append(
                    [
                        ids0,
                        int(Y[0] in ids0),
                        sum(v in ids0 for v in Y),
                        max(int(r["origin"]) - int(r["price"]) for r in docs),
                        sum(int(r["joins"]) for r in docs),
                    ]
                )
            trials.append(row)
        out.append([name, Y, trials])

    limits = []
    for limit in [16, 32, 64, 80, 96, 128]:
        for skip in [False, True]:
            data = []
            for name, seq in sorted(orders.items()):
                trial = []
                for ranking in seq:
                    chosen = []
                    probes = joins = 0
                    for i in ranking:
                        if len(chosen) == 5:
                            break
                        q = int(menus[name][i]["joins"])
                        probes += 1
                        if q + joins > limit:
                            if skip:
                                continue
                            break
                        joins += q
                        chosen.append(i)
                    trial.append(
                        [
                            len(chosen),
                            joins,
                            probes,
                            int(truth[name][0] in chosen),
                            sum(v in chosen for v in truth[name]),
                            chosen,
                        ]
                    )
                data.append([name, trial])
            totals = [
                [sum(t[j][i] for _, t in data) for i in range(5)] for j in range(4)
            ]
            limits.append([limit, skip, totals, data])
    # Remove arbitrary dictionary order at equal scores as a control.
    ties = []
    for s in [scores[0], scores[2]]:
        for rule in ["native", "reverse", "quote"]:
            rows = []
            for name, g in sorted(menus.items()):
                ranking = sorted(g, key=lambda i: (-s[i], i))
                cutoff = s[ranking[4]]
                strict = [i for i in ranking if s[i] > cutoff]
                equal = [i for i in ranking if s[i] == cutoff]
                observed = 0
                if len(strict) + len(equal) > 5:
                    if rule == "quote":
                        observed = len(equal)
                        equal.sort(key=lambda i: (int(g[i]["joins"]), i))
                    if rule == "reverse":
                        equal.reverse()
                chosen = strict + equal[: 5 - len(strict)]
                rows.append(
                    [
                        name,
                        len(equal),
                        observed,
                        sum(int(g[i]["joins"]) for i in chosen),
                        sum(v in chosen for v in truth[name]),
                        chosen,
                    ]
                )
            ties.append([rule, [sum(t[j] for t in rows) for j in (2, 3, 4)], rows])
    stats = dict(fresh=len(fresh), pins=digests, limits=limits, ties=ties)
    if family == "rewire":
        # The rewire family is a distinct action space. Record the
        # gain relative to each starting price, independent of memory IDs.
        def gain(v):
            return int(v["origin"]) - int(v["price"])

        stats["gains"] = [
            [
                name,
                len(set(truth[name]) & set(g)),
                max(gain(v) for v in g.values()),
                [
                    max(gain(g[i]) for i in dict(t)[name])
                    for rule, total, R in ties
                    for t in [[(r[0], r[-1]) for r in R]]
                ],
            ]
            for name, g in sorted(menus.items())
        ]
    return stats


def run(times, inputs):
    from .common import get

    r = {k: panel(k) for k in ("memory", "rewire")}
    assert r == get("founders")
    compatible = sorted(t.parent.parent.name for t in R.glob("*/founder/prices.tsv"))
    # Split by a fixed identifier suffix only as a retrospective diagnostic.

    g = r["rewire"]["gains"]
    return dict(
        folders=compatible,
        pins=r["rewire"]["pins"],
        fresh=r["memory"]["fresh"],
        halves=[
            [sum(z[3][i] == z[2] for z in g[k::2]) for i in range(3)] for k in (0, 1)
        ],
    )
