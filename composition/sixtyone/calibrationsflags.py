"""LXI. Paid contiguous training and self-describing unary deployment menus."""

from functools import cache
from itertools import product

from ..sixty.calibrationsreset import Price
from .calibrations import old, save

S = 10**6


@cache
def statistics(x, y, e, N):
    # At transition t record stays in even and odd jump parity. The
    # remaining transitions are all jumps, so parity is known.
    n = x + y
    D = n << e
    D0 = D**N
    labels = ((x, y), (y, x))
    a = {(0, 0): [(D0 // n * p,) * 2 for p, _ in labels]}
    H = [a]
    for t in range(N - 1):
        next_a = {}
        for (u, v), prior in a.items():
            parity = (t - u - v) % 2
            stay = (u + 1 - parity, v + parity)
            for k, states in [(stay, True), ((u, v), False)]:
                if k in next_a:
                    continue
                values = []
                for l, (f, g) in enumerate(prior):
                    p, q = labels[l ^ parity]
                    pa, pb = (p << e, D - q) if states else (q << e, q)
                    values.append((f // D * pa, g // D * pb))
                next_a[k] = values
        H.append(next_a)
        a = next_a
    return H, D0


def train(H, D0, menu, masked=False):
    # End-state actions fixed on full pilot histories. At the root the
    # first observed symbol costs one bit and supplies the orientation.
    bounds = []
    choices = {}
    for l in [None] if masked else [0, 1]:
        next_n = {}
        for t in reversed(range(len(H))):
            a = {}
            for (u, v), W in H[t].items():
                f, g = (
                    (sum(x for x, y in W), sum(y for x, y in W)) if l is None else W[l]
                )
                stop = max((g * G - f * L, i) for i, (G, L) in enumerate(menu))
                k = max((0, -1), stop)
                if t + 1 == len(H):
                    a[u, v] = k[0], g * max(G for G, L in menu)
                else:
                    p = (t - u - v) % 2
                    A, B = next_n[u + 1 - p, v + p], next_n[u, v]
                    act = A[0] + B[0] - (f + g) * S
                    if act > k[0]:
                        k = act, -2
                    a[u, v] = (k[0], max(k[0], A[1] + B[1] - (f + g) * S))
                if len(menu) > 1:
                    choices[l, t, u, v] = k[1]
            next_n = a
        bounds.append(next_n[0, 0])
    stop = max(0, max(G - L for G, L in menu) * D0)
    lo = max(stop, sum(z[0] for z in bounds) - 2 * D0 * S)
    hi = max(stop, sum(z[1] for z in bounds) - 2 * D0 * S)
    den = 2 * D0
    used = {}

    def walk(l, t, u, v):
        j = choices[l, t, u, v]
        if j == -2:
            p = (t - u - v) % 2
            walk(l, t + 1, u + 1 - p, v + p)
            walk(l, t + 1, u, v)
        elif j >= 0:
            used.setdefault(j, (l, t + 1, u, v))

    if choices and lo > stop:
        walk = cache(walk)
        for l in [None] if masked else [0, 1]:
            walk(l, 0, 0, 0)
    return [lo // den - S - 1, -((-hi) // den) - S, sorted(used.items())]


def tariff(p, q, delta, d, split, kind, r, extra=0):
    x, y = divmod(p.n, d if kind != "observe" else 2 * d - 1)
    count = x * (1 + (kind == "observe")) + (y > 0) + (kind == "observe" and y > d)
    allowance = delta - {"none": 0, "once": 10, "always": 10 * count}[r] - extra
    M = range(p.w + 1)
    offers = []
    for k, j in product(M, repeat=2) if split else ((k, k) for k in M):
        z, a = p.rates(p.x[0], k)
        t, b = p.rates(p.x[1], j)
        if (
            p.n * (z + t) + count * ((p.w + 2 + k + 1 + split * (j + 1)) * p.D + a + b)
            >= allowance * p.D
        ):
            continue

        def fee(r, k=k, j=j):
            T = [
                ((r.cost(d, (k, j), split, kind, h) - allowance * r.D) * S) // r.D
                for h in range(2)
            ]
            assert T[0] == T[1]
            return T[0]

        G = -fee(p)
        if G > 0:
            offers.append((G, fee(q), split, kind, k, j))
    assert all(H > G > 0 for G, H, *_ in offers)
    return offers


def efficient(offers):
    return [
        v
        for i, v in enumerate(offers)
        if not any(h < v[1] and g > v[0] for g, h, *_ in offers)
    ]


def run():
    data = []
    for x, y, z, c, _, _, e, T, A in old(60, "calibrationsreset"):
        if A is None:
            continue
        p, q = Price(x, y, e), Price(x, y, 0)
        H, D0 = statistics(x, y, e, 32)

        @cache
        def test(menu, H=H, D0=D0):
            return train(H, D0, menu), train(H, D0, menu, True)

        trials = []
        for i, S0 in enumerate(T):
            for kind, r, d, _, _, k, j, *_ in S0:
                M = tariff(p, q, z - c, d, i, kind, r)
                V = efficient(M)
                L = next((G, H) for G, H, _, _, s, t in M if (s, t) == (k, j))
                base = test((L,))
                bills = test(tuple(o[:2] for o in V))
                trials.append([i, kind, r, d, len(M), V, base, bills])
        dates = []
        if x == 279496:
            for i, kind, F in [
                (1, "observe", range(2235, 2243)),
                (0, "carry", range(1879, 1885)),
            ]:
                for d in F:
                    M = efficient(tariff(p, q, z - c, d, i, kind, "always"))
                    prices = test(tuple(o[:2] for o in M))
                    dates.append([i, d, M, prices])
        wide = []
        for d in [T[0][5][2], 2 * T[0][5][2], p.n]:
            V = efficient(
                [
                    o
                    for k, s in product(("plain", "carry", "observe"), (0, 1))
                    for o in tariff(p, q, z - c, d, s, k, "always", 3)
                ]
            )
            if V:
                costs = test(tuple(o[:2] for o in V))
                wide.append([d, V, costs])
        data.append({"x": x, "first": trials, "dates": dates, "optional": wide})
        statistics.cache_clear()
    return data


if __name__ == "__main__":
    save(run())
