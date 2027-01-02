"""One purchased action versus a late mixture, and one transferable grant."""

from itertools import combinations, product

from ..sixtyfive.choicesblend import common, data, past, study
from ..sixtyfour.choicesparents import sumset
from ._write import emit


def angles():
    old, _ = data()
    charts = [{}, {}]
    for j, u, h, g, t, left, right, v in past(61, "choicesangles")["paired"]:
        charts[h].setdefault(j, [[] for _ in range(5)])[g].append((v > 0) - (v < 0))
    panels = []
    A = study(old, charts, False) + study(old, charts, True)
    for L, R in zip(A, common()):
        Z = []
        for (t, p), (u, q) in zip(L, R):
            assert t == u
            Z.append((t, [x for w in p + q for x in w]))
        panels.append(Z)
    train = (0, 1, 6, 7)

    def score(i):
        return [sum(w[i] for t, w in z) for z in panels]

    base = list(map(score, range(48)))
    best = (0,)
    for j in range(20):
        tags = sorted({t[j] for d in train for t, v in panels[d]})
        bins = [
            [
                [sum(v[i] for t, v in clients if t[j] == g) for clients in panels]
                for i in range(48)
            ]
            for g in tags
        ]
        for x, y in product(range(24), range(24, 48)):
            floor = min(max(base[i][d] for d in train) for i in (x, y))
            for z in range(1, (1 << len(tags)) - 1):
                k = [b[y if z >> p & 1 else x] for p, b in enumerate(bins)]
                value = max(64 + sum(a[d] for a in k) for d in train)
                key = (floor - value, j, x, y, z)
                best = max(best, key)
    gain, j, x, y, z = best
    tags = sorted({t[j] for d in train for t, v in panels[d]})
    policy = {k: y if z >> i & 1 else x for i, k in enumerate(tags)}
    raw = [
        [
            sum(1 + v[policy.get(t[j], x)] for t, v in q),
            sum(t[j] == "." for t, v in q),
            sum(t[j] not in policy for t, v in q),
        ]
        for q in panels
    ]
    print(best, policy, raw, base[x], base[y], flush=True)
    return {
        "gain": gain,
        "tag": j,
        "policy": policy,
        "live": raw,
        "bases": [base[x], base[y]],
    }


def transfer():
    M = [v for v, t in past(61, "choicesexpiry")["paid"]["original"]]
    records = past(63, "choicescalendar")["bookings"]
    old = records[0][1]
    result = []
    for t, U, V, links, *_ in records:
        queries = sorted({0, *[M[i] for i in U + V + old]})
        for size in range(4):
            for r in combinations(old, size):
                held = sumset(r, M)

                def price(stock, queries=queries, held=held):
                    charges = {0: 0}
                    for x in stock:
                        for a, k in list(charges.items()):
                            charges[a | M[x]] = min(k + 1, charges.get(a | M[x], 99))
                    out = []
                    for q in queries:
                        vals = [
                            min(
                                k + (q & ~(a | held | b)).bit_count()
                                for a, k in charges.items()
                            )
                            for b in [0, *map(M.__getitem__, old)]
                        ]
                        out.append((vals[0], min(vals)))
                    return out

                services = {}
                policies = []
                for p in product(*links):
                    invoices = []
                    for f in range(len(U)):
                        x = price(U[:f] + U[f + 1 :])
                        live = [j for j in range(len(V)) if p[j] != f]
                        ZZ = [tuple(V[j] for j in live if j != k) for k in live]
                        for Z in ZZ:
                            if Z not in services:
                                services[Z] = price(Z)
                        bottom = []
                        for i, j in product(range(len(queries)), repeat=2):
                            a, b = x[i]
                            y = [services[z][j] for z in ZZ]
                            late = max(min(b + c, a + d) for c, d in y)
                            early = min(
                                b + max(c for c, d in y), a + max(d for c, d in y)
                            )
                            bottom.append((late, early))
                        invoices.append(bottom)
                    policies.append(
                        [tuple(max(c) for c in zip(*v)) for v in zip(*invoices)]
                    )
                gaps = [
                    (k, *divmod(i, len(queries)), a, b)
                    for k, p in enumerate(policies)
                    for i, (a, b) in enumerate(p)
                    if a != b
                ]
                result.append([t, r, queries, len(gaps), gaps[:2], policies[0]])
    print([(a, r, g) for a, r, q, g, *_ in result], flush=True)
    return result


def run():
    return {"angles": angles(), "demand": transfer()}


if __name__ == "__main__":
    emit(run)
