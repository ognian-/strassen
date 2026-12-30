"""Frozen LVII follow-up to LVI's angular instruments.

Predict that the middle three first signs can save training money at 1,7,
but fail on held charts against pooled B. Control with an even-odd permutation
of each physical bin and its reverse, decided before evaluating that panel.
"""

from collections import Counter, defaultdict

from ..fiftysix.anglepick import compare, expose, fit, loss
from .choicesbase import archive, normalized, past

SEQUENCE = (
    (1, 0),
    (2, 0),
    (3, 0),
    (0, 0),
    (4, 0),
    (1, 1),
    (2, 1),
    (3, 1),
    (0, 1),
    (4, 1),
)


def pilot(chart):
    return "".join(
        {-1: "-", 0: "0", 1: "+", None: "."}[chart[b][0][j]] for b, j in SEQUENCE
    )


def instrument(rows, fee, rent):
    fits = []
    for group in (rows[0] + rows[1], *rows):
        fits.append([fit([x[q] for x in group], rent, fee) for q in range(5)])

    def decide(chart, i):
        m, j = divmod(i, 4)
        readings = [fits[m][b](x, j) for b, (x, _) in enumerate(chart)]
        return fee * (int(j >= 2) + sum(a[1] for a in readings)), [
            a[0] for a in readings
        ]

    return decide


def bill(answer, chart, rent):
    return answer[0] + sum(
        loss(z, a, rent) for (_, z), a in zip(chart, answer[1], strict=True)
    )


def policies(rows, decide, price, rent, ceiling):
    # Every exposure has equal weight at a purchase. Training gross losses count held rows.
    words = list(map(pilot, rows))
    losses = [
        [bill(decide(chart, i), chart, rent) for i in range(12)] for chart in rows
    ]

    def grow(key, branch):
        stop, choice = min((sum(losses[n][i] for n in branch), i) for i in range(12))
        leaf = {"stop": choice, "cost": stop}
        if len(key) < ceiling:
            by = defaultdict(list)
            for n in branch:
                by[words[n][len(key)]].append(n)
            children = {k: grow(key + k, v) for k, v in by.items()}
            keep = len(branch) * price + sum(c["cost"] for c in children.values())
            if keep < stop:
                return {"stop": choice, "cost": keep, "branches": children}
        return leaf

    return grow("", list(range(len(rows))))


def apply(tree, chart, decide, price):
    k = 0
    z = pilot(chart)
    while "branches" in tree:
        k += 1
        if z[k - 1] not in tree["branches"]:
            break
        tree = tree["branches"][z[k - 1]]
    answer = decide(chart, tree["stop"])
    return (answer[0] + k * price, answer[1]), k, tree["stop"]


def collisions(pop):
    groups = [list(map(pilot, g)) for g in pop]
    out = []
    for h in range(11):
        u, v = [Counter(s[:h] for s in g) for g in groups]
        overlap = sum((u & v).values())
        same = sum(a[:h] == b[:h] for a, b in zip(*groups, strict=True))
        out.append([same, overlap])
    return out


def series(ordered, fee, rent, shuffle):
    records = ordered
    if shuffle:
        records = [(i, [z[::2] + z[1::2] for z in chart]) for i, chart in ordered]
    train = [expose(records[:64], r) for r in range(2)]
    held = [expose(records[64:], r) for r in range(2)]
    training = train[0] + train[1]
    fresh = held[0] + held[1]
    decide = instrument(train, fee, rent)

    def score(pan):
        return [
            sum(bill(decide(chart, i), chart, rent) for chart in pan) for i in range(12)
        ]

    tables = list(map(score, [*train, *held]))
    witnesses = []
    for ceiling in (0, 1, 2, 3, 5, 10):
        rule = policies(training, decide, fee, rent, ceiling)

        def price(pop, rule=rule):
            return sum(bill(apply(rule, z, decide, fee)[0], z, rent) for z in pop)

        assert price(training) == rule["cost"]
        results = [apply(rule, z, decide, fee) for z in fresh]
        risks = [
            compare(ans, decide(z, 0), z, rent)
            for (ans, _, _), z in zip(results, fresh, strict=True)
        ]
        reg = list(map(sum, zip(*risks, strict=True)))
        assert reg[0] == price(fresh) - tables[2][0] - tables[3][0]
        witnesses.append(
            {
                "limit": ceiling,
                "policy": rule,
                "bills": list(map(price, held)),
                "regret": reg,
                "buys": sorted(Counter((k, i) for _, k, i in results).items()),
            }
        )
    if not shuffle and fee == 1 and rent == 7:
        paidS = sum(t[i] for t, i in zip(tables[2:], (5, 9), strict=True)) + 128
        paidF = sum(t[i] for t, i in zip(tables[2:], (6, 10), strict=True)) + 128
        assert paidF - paidS == -113 and paidF - sum(t[1] for t in tables[2:]) == 15
        assert tables[2][0] + tables[3][0] == 4090
    return {
        "order": shuffle,
        "fee": fee,
        "rent": rent,
        "tables": tables,
        "witnesses": witnesses,
        "ambiguity": [collisions(g) for g in (train, held)],
    }


def _report():
    data = past(56, "angleseries")
    ordered = data["ordered"]
    assert [i for i, _ in ordered] == [*range(242, 306), *range(354, 418)]
    return [series(ordered, 1, r, s) for s in (False, True) for r in (3, 7)]


def run(times=None, inputs=None):
    return normalized(_report())


if __name__ == "__main__":
    archive("pilots", run)
