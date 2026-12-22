"""Early installation, two disclosed classes, one request on either side of selection."""

from fractions import Fraction as F
from math import gcd, lcm

from ..thirty.common import earlier, old


def run(times, inputs, fresh=1, prices=None, rescue=None):
    panel = earlier("paired")
    alphabet = panel["masks"]
    n = len(alphabet)
    N = 1 << n
    classes = {}
    for r in panel["cuts"]:
        d = {}
        for i, (ms, b, ops, ds) in enumerate(r["prices"]):
            if not set(ms) <= set(alphabet):
                continue
            assert len(ds) == 8 and all(gcd(det, 6) == 1 for det in ds)
            assert b == len(ops) + sum(m.bit_count() for j, c, m, s in ops)
            u = sum(1 << alphabet.index(m) for m in set(ms))
            h = u, len(ms)
            d[h] = min(d.get(h, (10**6,)), (b, i))
        classes.setdefault(r["id"][0], []).append(d)
    inf = 10**9

    def solve(ds, x, y, unit):
        dp = {0: (0, ())}
        for d in ds:
            step = {}
            for (u, m), (b, i) in d.items():
                c = b * unit + y * m
                for a, (t, p) in dp.items():
                    h = u | a
                    if h not in step or step[h][0] > c + t:
                        step[h] = (c + t, p + (i,))
            dp = step
        costs = [inf] * N
        origins = [None] * N
        for a, (t, p) in dp.items():
            costs[a], origins[a] = t, a
        for j in range(n):
            bit = 1 << j
            for a in range(N):
                if a & bit and costs[a ^ bit] < costs[a]:
                    costs[a], origins[a] = costs[a ^ bit], origins[a ^ bit]
        return costs, lambda h: [origins[h], dp[origins[h]][1]]

    def quotes(costs, x, req, price):
        installed = list(range(N))
        costs = [
            v + 2 * x * (i.bit_count() + price * bool(req & ~i))
            for i, v in enumerate(costs)
        ]
        for j in range(n):
            bit = 1 << j
            for a in range(N):
                if not a & bit and costs[a | bit] < costs[a]:
                    costs[a], installed[a] = costs[a | bit], installed[a | bit]

        return costs, installed

    out = []
    for price in prices or ((1, 3) if fresh == 1 else (3,)):
        for row in old("lifts")["results"][:15]:
            a, b = map(F, [row["x"], row["y"]])
            u = lcm(a.denominator, b.denominator)
            x, y = int(a * u), int(b * u)
            (left, v), (r, w) = [solve(classes[k], x, y, u) for k in ("2", "9")]
            # Exact label, ambiguity on even first addresses, or no label
            # until installation. In an ambiguous branch price one common bank.
            by_request = [
                sum(
                    1 << j
                    for j, v in enumerate(alphabet)
                    if v & u and (v & ~u).bit_count() >= fresh
                )
                for u in alphabet
            ]
            impossible = [j for j, t in enumerate(by_request) if not t]
            if len(impossible) == n:
                out.append([price, impossible, str(a), str(b), u])
                continue
            fees = [
                price if fresh == 1 else (1 if j % 2 == 0 else price) for j in range(n)
            ]
            if rescue:
                out.append(
                    rescue(alphabet, price, a, b, u, x, left, r, by_request, fees)
                )
                continue
            menus = {
                (req, fee): [
                    quotes(d, x, req, fee) for d in (left, r, list(map(max, left, r)))
                ]
                for req, fee in sorted(set(zip(by_request, fees)))
            }
            by_request = list(zip(by_request, fees))
            exact = {t: list(map(max, q[0][0], q[1][0])) for t, q in menus.items()}

            def scenario(hidden):
                by = [
                    menus[h][2][0] if j in hidden else exact[h]
                    for j, h in enumerate(by_request)
                ]

                def price(i):
                    return (
                        max(
                            c[i | 1 << j]
                            for j, c in enumerate(by)
                            if j not in impossible
                        )
                        - x * i.bit_count()
                    )

                vals = list(map(price, range(N)))
                t = min(vals)
                i = vals.index(t)
                seq = []
                for j in range(n):
                    if j in impossible:
                        continue
                    s = i | 1 << j
                    q = 2 if j in hidden else 0
                    M = menus[by_request[j]]
                    h = M[q][1][s]
                    g = M[q or 1][1][s]
                    seq.append([h, v(h), g, w(g)])
                return [t, vals[0], vals.count(t), i, seq]

            out.append(
                [
                    price,
                    impossible,
                    str(a),
                    str(b),
                    u,
                    *map(scenario, [(), range(0, n, 2), range(n)]),
                ]
            )
    return out
