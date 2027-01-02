"""Sharp grant regret before the second demand, and overlap controls."""

from itertools import combinations, product

from ..sixtyfour.choicesparents import past, sumset
from ._write import emit


def study():
    M = [v for v, t in past(61, "choicesexpiry")["paid"]["original"]]
    records = past(63, "choicescalendar")["bookings"]
    old = records[0][1]
    result = []
    for t, U, V, links, *_ in records:
        for i in range(4):
            for r in combinations(old, i):
                h = sumset(r, M)
                memo = {}

                def price(stock, h=h, memo=memo):
                    if stock not in memo:
                        charges = {h: 0}
                        for x in stock:
                            for q, b in list(charges.items()):
                                charges[q | M[x]] = min(
                                    b + 1, charges.get(q | M[x], 99)
                                )
                        memo[stock] = max(
                            min((M[s] & ~a).bit_count() + b for a, b in charges.items())
                            for s in old
                        )
                    return memo[stock]

                early = [price(tuple(U[:f] + U[f + 1 :])) for f in range(len(U))]
                vals = []
                for p in product(*links):
                    costs = []
                    for f, a in enumerate(early):
                        w = [j for j in range(len(V)) if p[j] != f]
                        D = max(price(tuple(V[j] for j in w if j != z)) for z in w)
                        costs.append([a, D, min(a, D // 2)])
                    vals.append(costs)
                print(t, r, sorted({max(q[2] for q in v) for v in vals}), flush=True)
                result.append([t, r, vals])
    return result


def run():
    T = past(66, "guardsrank")["visits"]
    for s, k, l, q in T:
        if s == k and l == -1:
            print([r for r in q if r[2]], flush=True)
        if s != k and l == -1:
            print(q[:4], flush=True)
    print("terms", len(past(66, "choicesheld")["terms"]), flush=True)
    print(
        "over",
        [
            (c, d, a, b, l, t)
            for c, d, a, b, rows in past(66, "choicesmate")
            for l, t, *_ in rows
            if t > 2
        ],
        flush=True,
    )
    return study()


if __name__ == "__main__":
    emit(run)
