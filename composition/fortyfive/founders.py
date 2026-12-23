"""Score the A18 dictionary on disjoint A26 starts with a threshold fitted on A25."""

from collections import Counter, defaultdict
from hashlib import sha256

from ..thirtyeight.founders import R, panel, read
from .common import get


def replay(times, inputs, cohort, bound=None):
    A = R / "larch3-A18-B18.gDtsiCTc/founder"
    B = cohort
    pins = {}

    def table(folder, name):
        p = folder / f"{name}.tsv"
        pins[f"{folder.parent.name}/{folder.name}/{name}"] = sha256(
            p.read_bytes()
        ).hexdigest()
        return list(read(p))

    def key(t):
        return tuple(t[k] for k in ("m", "d", "x"))

    original = {key(t): int(t["id"]) for t in table(A, "dictionary")}
    scores = Counter()
    for r in table(A, "training"):
        scores[original[key(r)]] += int(r["gain"])
    truth = defaultdict(set)

    import os
    import sys
    from pathlib import Path

    root = Path(os.environ["OGI_PHYLO"]) / "tests/topology_family"
    sys.path.insert(0, str(root))
    from a15_founder import Experiment, parse
    from t18_founder_addresses import Shape, apply, describe, encode
    from t18_founder_predict import Bank

    for name in ["a15_founder", "t18_founder_addresses", "t18_founder_predict"]:
        pins[name] = sha256((root / (name + ".py")).read_bytes()).hexdigest()
    e = Experiment(R)
    bank = Bank(A, e)
    prices = []
    prior = R / "larch3-A19-B19.eMcgLgLA/temporal"
    known = {t["key"] for folder in [A, prior] for t in table(folder, "direct")}
    known.update(
        t["key"] for t in table(R / "larch3-A20-B20.Y4qyDlQF/temporal", "direct")
    )
    known.update(
        t["key"] for t in table(R / "larch3-A21-B21.zMYXFzug/temporal", "lineages")
    )
    known.update(
        t["key"] for t in table(R / "larch3-A23-B23.7YViPMG3/temporal", "lineages")
    )
    if cohort:
        known.update(
            t["key"] for t in table(R / "larch3-A24-B24.zSsgzIxi/temporal", "lineages")
        )
    data = defaultdict(list)
    known.update(
        t["key"] for t in table(R / "larch3-A25-B25.utnRMJaI/temporal", "lineages")
    )
    if bound:
        for folder in sorted((R / "larch3-A26-B26.aSa3Lwr5/temporal").glob("prefix-*")):
            known.update(t["key"] for t in table(folder, "native"))
    for t in [
        t for folder in sorted(B.glob("prefix-*")) for t in table(folder, "native")
    ]:
        data[t["seed"] + "-de-novo"].append(t)
    for v in data.values():
        v.sort(key=lambda t: int(t["step"]))
    direct = [v[0] for v in data.values()]
    assert not {t["key"] for t in direct} & known
    for n, seq in sorted(data.items()):
        shape = Shape(e, parse(seq[0]["clades"]))
        t = shape.render(e)
        source = e.score(t)
        assert t.key.hex() == seq[0]["key"] and source == int(seq[0]["score"])
        _, orders = bank.priorities(shape, seq[0]["key"])
        for tag in ["history", "rewire"]:
            for a in orders[tag]:
                lo = bound(t, a) if bound else 0
                before = e.work["join"]
                after = e.score(apply(e, t, a))
                assert (max(lo) if isinstance(lo, list) else lo) <= e.work[
                    "join"
                ] - before
                m, d, x = encode(a)
                prices.append(
                    dict(
                        family=tag,
                        lineage=n,
                        m=m,
                        d=d,
                        x=x,
                        origin=source,
                        price=after,
                        lower=lo,
                        joins=e.work["join"] - before,
                    )
                )
        for row in seq[1:6]:
            nextshape = Shape(e, parse(row["clades"]))
            act = describe(e, shape, nextshape, row["key"])
            truth[n].add(tuple(encode(act)))
            shape = nextshape
    assert len(truth) == len(direct)
    controls = panel("rewire")["gains"]
    assert not {t[0] for t in controls} & set(truth)
    ref = [sum(t[-1][i] == t[2] for t in controls) for i in range(3)]
    assert ref == [5, 23, 12]
    result = {}
    for family in ["history"]:
        ids = original.copy()
        plans = defaultdict(dict)
        for t in prices:
            if t["family"] == family and t["lineage"].endswith("-de-novo"):
                plans[t["lineage"]][key(t)] = t
        fresh = sorted({x for g in plans.values() for x in g if x not in ids})
        base = max(ids.values()) + 1
        ids.update({x: base + i for i, x in enumerate(fresh)})
        rows = []
        for name, g in sorted(plans.items()):
            assert len(g) >= 5
            ranking = sorted(g, key=lambda x: (-scores[ids[x]], ids[x]))
            cutoff = scores[ids[ranking[4]]]
            strict = [x for x in ranking if scores[ids[x]] > cutoff]
            tied = [x for x in ranking if scores[ids[x]] == cutoff]

            def gain(x):
                return int(g[x]["origin"]) - int(g[x]["price"])

            best = max(map(gain, g))
            trials = []
            for rule in range(3, 4):
                suffix = (
                    tied
                    if rule == 0
                    else tied[::-1]
                    if rule in (1, 3)
                    else sorted(tied, key=lambda x: (int(g[x]["joins"]), ids[x]))
                )
                chosen = []
                budget = 96
                quotes = 0
                for item in (strict + suffix)[:5]:
                    if (
                        rule == 3
                        and chosen
                        and (len(chosen) == 1 or gain(chosen[0]) > 0)
                    ):
                        break
                    quotes += 1
                    bill = int(g[item]["joins"])
                    if bill > budget:
                        break
                    budget -= bill
                    chosen.append(item)
                val = max([0, *map(gain, chosen)])
                trials.append(
                    [
                        int(max(best, 0) == val),
                        val,
                        len(set(chosen) & truth[name]),
                        sum(int(g[x]["joins"]) for x in chosen),
                        [ids[x] for x in chosen],
                        quotes,
                        [gain(x) for x in chosen],
                        *(
                            [g[ranking[0] if strict else suffix[0]]["lower"]]
                            if bound
                            else []
                        ),
                    ]
                )
            rows.append(
                [name, len(g), best, len(set(g) & truth[name]), len(tied), trials]
            )
        result[family] = dict(
            fresh=len(fresh),
            rows=rows,
            quotes=[sum(t[-1][i][5] for t in rows) for i in range(1)],
            summary=[
                [sum(t[-1][i][j] for t in rows) for j in range(4)] for i in range(1)
            ],
        )
    return dict(
        prices=prices,
        truth={n: sorted(g) for n, g in truth.items()},
        control=ref,
        pins=pins,
        result=result,
    )


def run(times, inputs):
    train = get("founders")["rows"]

    def net(rows, h, rate):
        take = [r[-1][0] for r in rows if r[-1][0][3] <= h]
        return [
            sum(rate * r[1] - r[3] - r[5] for r in take),
            len(take),
            sum(r[1] for r in take),
            sum(r[3] for r in take),
        ]

    policies = [
        (
            rate,
            max((net(train, h, rate), h) for h in {0, *(r[-1][0][3] for r in train)}),
        )
        for rate in (4, 8, 16, 32)
    ]
    test = replay(times, inputs, R / "larch3-A26-B26.aSa3Lwr5/temporal")
    rows = test["result"]["history"]["rows"]
    return dict(
        pins=test["pins"],
        rows=rows,
        prices=[
            [r, h, v, net(rows, h, r), net(rows, 10**9, r)] for r, (v, h) in policies
        ],
    )
