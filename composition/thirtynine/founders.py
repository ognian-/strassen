"""Apply the A18 dictionary and tie break to disjoint A19 starts."""

from ..thirtyeight.founders import R, read, panel
from collections import Counter, defaultdict
from hashlib import sha256


def run(times, inputs):
    A = R / "larch3-A18-B18.gDtsiCTc/founder"
    B = R / "larch3-A19-B19.eMcgLgLA/temporal"
    pins = {}

    def table(folder, name):
        p = folder / f"{name}.tsv"
        pins[f"{folder.name}/{name}"] = sha256(p.read_bytes()).hexdigest()
        return list(read(p))

    def key(t):
        return tuple(t[k] for k in ("m", "d", "x"))

    original = {key(t): int(t["id"]) for t in table(A, "dictionary")}
    scores = Counter()
    for r in table(A, "training"):
        scores[original[key(r)]] += int(r["gain"])
    truth = defaultdict(set)
    for r in table(B, "events"):
        if int(r["step"]) < 5:
            truth[r["lineage"]].add(key(r))
    controls = panel("rewire")["gains"]
    assert not {t[0] for t in controls} & set(truth)
    ref = [sum(t[-1][i] == t[2] for t in controls) for i in range(3)]
    assert ref == [5, 23, 12]
    result = {}
    for family in ["rewire", "history"]:
        ids = original.copy()
        plans = defaultdict(dict)
        for t in table(B, "prices"):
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
            for rule in range(3):
                suffix = (
                    tied
                    if rule == 0
                    else tied[::-1]
                    if rule == 1
                    else sorted(tied, key=lambda x: (int(g[x]["joins"]), ids[x]))
                )
                chosen = (strict + suffix)[:5]
                val = max(map(gain, chosen))
                trials.append(
                    [
                        int(best == val),
                        val,
                        len(set(chosen) & truth[name]),
                        sum(int(g[x]["joins"]) for x in chosen),
                        [ids[x] for x in chosen],
                    ]
                )
            rows.append(
                [name, len(g), best, len(set(g) & truth[name]), len(tied), trials]
            )
        result[family] = dict(
            fresh=len(fresh),
            rows=rows,
            summary=[
                [sum(t[-1][i][j] for t in rows) for j in range(4)] for i in range(3)
            ],
        )
    return dict(control=ref, pins=pins, result=result)
