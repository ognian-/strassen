"""Price frequencies, a second sign and a prior order signal on frozen exposures."""

from collections import Counter, defaultdict

from ..fiftyfour.anglebound import closed, dp
from ..fortyseven.common import get

REQUIRES = ("angleseries",)


def loss(counts, action, rent):
    return (
        sum(counts.values()) * rent
        if action is None
        else 10 * (sum(counts.values()) - counts[action])
    )


def face(z):
    return ((z + [None])[0], (z + [None, None])[1], len(z)), Counter(z[2:])


def keys(x, i):
    a, b, n = x
    return ((), (a,), (a, b), (a, n), (a, b, n))[i + 1]


def fit(training, rent, fee):
    model = defaultdict(Counter)
    for x, z in training:
        for i in range(-1, 4):
            model[i, keys(x, i)].update(z)

    def predict(x, i):
        for j in ([0, -1], [1, 0, -1], [2, 0, -1], [3, 1, 0, -1])[i]:
            c = model[j, keys(x, j)]
            if c:
                a = min(c, key=lambda s: (-c[s], s))
                if loss(c, None, rent) < loss(c, a, rent):
                    return None
                return a
        return -1

    gain = Counter()
    for x, z in training:
        for i in (0, 2):
            gain[i, keys(x, i)] += (
                loss(z, predict(x, i), rent) - loss(z, predict(x, i + 1), rent) - fee
            )

    def choose(x, i):
        base = i & 2
        buy = i % 2 and gain[base, keys(x, base)] > 0
        return predict(x, base + buy), int(buy)

    return choose


def expose(rows, r):
    return [[face(z[::-1] if r else z) for z in chart] for _, chart in rows]


def assess(choices, views, fee, rent, i, paid):
    per = [[0, 0, 0, 0, 0] for _ in range(5)]
    records = []
    for chart in views:
        actions = []
        bill = (paid + int(i >= 2)) * fee
        for q, (x, z) in enumerate(chart):
            a, k = choices[q](x, i)
            actions.append(a)
            bill += k * fee
            gross = loss(z, a, rent)
            n = sum(z.values())
            per[q] = [
                v + w
                for v, w in zip(
                    per[q],
                    (n, n * (a is None), 0 if a is None else gross // 10, k, gross),
                    strict=True,
                )
            ]
        records.append((bill, actions))
    return records, [sum(r[4] for r in per) + sum(t for t, _ in records), per]


def compare(A, B, chart, rent):
    (f, u), (g, v) = A, B
    a = b = 0
    d = real = f - g
    for p, q, (_, z) in zip(u, v, chart, strict=True):
        if p == q:
            continue
        n = sum(z.values())
        if p is None or q is None:
            b += n
            d += n * (rent - 5) * (1 if p is None else -1)
        else:
            a += n
        real += loss(z, p, rent) - loss(z, q, rent)
    assert abs(real - d) <= 10 * a + 5 * b and (real - d - 5 * b) % 10 == 0
    costs = []
    for c in (0, 5):
        val, r = closed(a, b, d, a + b, c)
        assert val == dp(a, b, d, a + b, c)
        costs.extend([val, r])
    return [
        real,
        max(0, real if d <= 0 else -real),
        10 * a + 5 * b,
        max(0, 10 * a + 5 * b - abs(d)),
        *costs,
    ]


def report(training, fresh, fee, rent):
    rows = []
    frozen = []
    for pool in (True, False):
        models = []
        for r in range(2):
            train = training[0] + training[1] if pool else training[r]
            models.append([fit([x[q] for x in train], rent, fee) for q in range(5)])
        exposure = []
        for r in range(2):
            menu = []
            for i in range(4):
                _, before = assess(models[r], training[r], fee, rent, i, not pool)
                rec, after = assess(models[r], fresh[r], fee, rent, i, not pool)
                menu.append([before, after])
                frozen.append(rec)
            exposure.append(menu)
        rows.append(exposure)

    # Pooled purchases cannot use the exposure order to change menu.
    def total(s, i, t):
        return sum(rows[s][r][i][t][0] for r in range(2))

    i = min(range(4), key=lambda j: total(0, j, 0))
    ks = [min(range(4), key=lambda j: rows[1][r][j][0][0]) for r in range(2)]
    paid = [sum(rows[1][r][ks[r]][t][0] for r in range(2)) for t in range(2)]
    pooled = [total(0, i, t) for t in range(2)]
    select = paid[0] < pooled[0]
    risk = []
    for m, n, a, b in (
        (1, 1, [2] * 2, [1] * 2),
        (1, 1, [0] * 2, [3] * 2),
        (1, 1, [0] * 2, [2] * 2),
        (1, 1, [0] * 2, [1] * 2),
        (1, 0, ks, [i] * 2),
        (int(select), 0, ks if select else [i] * 2, [0] * 2),
        (1, 0, [2] * 2, [1] * 2),
    ):
        blocks = []
        for r in range(2):
            answers = [
                compare(A, B, z, rent)
                for A, B, z in zip(
                    frozen[8 * m + 4 * r + a[r]],
                    frozen[8 * n + 4 * r + b[r]],
                    fresh[r],
                    strict=True,
                )
            ]
            t = list(map(sum, zip(*answers, strict=True)))
            assert t[0] == rows[m][r][a[r]][1][0] - rows[n][r][b[r]][1][0]
            blocks.append(t)
        risk.append(blocks)
    return {
        "rent": rent,
        "fee": fee,
        "rows": rows,
        "pooled": [i, *pooled],
        "paid": [ks, *paid],
        "select": select,
        "risk": risk,
    }


def run(times, inputs):
    z = get("angleseries", inputs)["ordered"]
    assert [j for j, _ in z] == [*range(242, 306), *range(354, 418)]
    train = [expose(z[:64], r) for r in range(2)]
    test = [expose(z[64:], r) for r in range(2)]
    return [report(train, test, p, a) for p in (0, 1, 2, 5) for a in (3, 5, 7, 10)]
