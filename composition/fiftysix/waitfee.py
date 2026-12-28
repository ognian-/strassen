"""Install the first nonsingleton group after a chosen number of direct passes."""

from fractions import Fraction as Q
from itertools import chain, product

from ..fiftyfour.common import past


def intervals(lines):
    answer = []
    for i, (a, b) in enumerate(lines):
        low, high = 1, None
        for j, (c, d) in enumerate(lines):
            k = c - a - (j < i)
            if b == d:
                if k < 0:
                    break
            elif b < d:
                low = max(low, -(k // (d - b)))
            else:
                h = k // (b - d)
                high = h if high is None else min(h, high)
        else:
            if high is None or high >= low:
                answer.append([low, high, i])
    answer.sort()
    assert answer[0][0] == 1 and answer[-1][1] is None
    return answer


def prices(lines, h):
    return [a + h * b for a, b in lines]


def ratio(lines, delay, j):
    """Stop points include zero-based menu switch boundaries and infinity."""
    events = intervals(lines)
    c = lines[0][1]
    horizon = {1, delay + 1}
    if delay:
        horizon.add(delay)
    for l, h, _ in events:
        horizon.add(l)
        if h:
            horizon.add(h)
    a, b = lines[j]
    return max(
        [(Q(b, min(s for _, s in lines)), 0)]
        + [
            (
                Q(
                    c * h if h <= delay else delay * c + a + (h - delay) * b,
                    min(prices(lines, h)),
                ),
                h,
            )
            for h in horizon
        ]
    )


def optimize(tapes):
    """After H the horizon adversary has only one moving constraint per tape."""
    H = max(intervals(t)[-1][0] for t in tapes)
    rows = []
    for j in range(len(tapes[0])):
        tail = []
        for t in tapes:
            c = t[0][1]
            a, b = t[min(range(len(t)), key=lambda i: (t[i][1], t[i][0]))]
            p = sum(t[j]) - c
            assert p >= 0 and a >= 0 and b > 0
            tail.append((c, p, a, b))
        low, high = 0, 0
        plus = [z for z in tail if z[0] * z[2] >= z[1] * z[3]]
        minus = [z for z in tail if z not in plus]
        if plus and minus:

            def crossed(d, plus=plus, minus=minus):
                def peak(L):
                    return max(Q((d + 1) * c + p, (d + 1) * b + a) for c, p, a, b in L)

                return peak(plus) >= peak(minus)

            # If no crossing occurs, delaying forever is weakly better.
            if max(Q(c, b) for c, p, a, b in plus) > max(
                Q(c, b) for c, p, a, b in minus
            ):
                low, high = H, H + 1
                while not crossed(high):
                    high *= 2
                while low + 1 < high:
                    m = (low + high) // 2
                    if crossed(m):
                        high = m
                    else:
                        low = m
        delays = sorted({*range(H + 1), low, high})
        costs = [(max(ratio(t, d, j)[0] for t in tapes), d) for d in delays]
        q, d = min(costs)
        rows.append(
            [
                str(q),
                d,
                [[str(v), h] for v, h in (ratio(t, d, j) for t in tapes)],
                delays[-2:],
            ]
        )
    j = min(range(len(rows)), key=lambda i: (Q(rows[i][0]), i))
    return {"horizon": H, "winner": j, "options": rows}


def report(G, ttl):
    def bill(h):
        R = [
            next(u for k, t, u, _ in row["expiry"] if k == h and t == ttl) for row in G
        ]
        return [h * sum(t["profile"][3] for t in G)] + [
            7 + sum(r[i][0] for r in R) for i in (0, 1)
        ]

    lines = [[2 * a - b, b - a] for a, b in zip(bill(1), bill(2), strict=True)]
    assert all(bill(h) == prices(lines, h) for h in (4, 8))
    return lines


def game(tapes, H=5):
    """Find exact distribution candidates from a finite game. Certify the unbounded horizon separately."""
    G = tapes[:4]
    acts = [(0, 0)] + [(s, d) for s in (1, 2) for d in range(H + 1)]
    events = [(i, h) for i in range(len(G)) for h in range(H + 1)]

    def cost(g, h, j, d):
        c = g[0][1]
        a, b = g[j]
        if h == 0:
            return Q(b, min(v for u, v in g))
        return Q(
            c * h if h <= d else c * d + a + (h - d) * b, min(u + h * v for u, v in g)
        )

    A = [[cost(G[i], h, j, d) for j, d in acts] for i, h in events]
    m, n = len(events), len(acts)
    T = [r + [Q(i == k) for i in range(m)] + [Q(1)] for k, r in enumerate(A)]
    T.append([Q(-1)] * n + [Q(0)] * (m + 1))
    B = [n + i for i in range(m)]
    count = 0
    while min(T[-1][:-1]) < 0:
        j = next(j for j, r in enumerate(T[-1][:-1]) if r < 0)
        _, _, p = min((r[-1] / r[j], B[i], i) for i, r in enumerate(T[:-1]) if r[j] > 0)
        B[p] = j
        T[p] = [t / T[p][j] for t in T[p]]
        for i, t in enumerate(T):
            if i != p and t[j]:
                T[i] = [z - t[j] * u if u else z for z, u in zip(t, T[p])]
        count += 1
    R = 1 / T[-1][-1]
    primal = [(acts[j], T[i][-1] * R) for i, j in enumerate(B) if j < n and T[i][-1]]
    dual = [(events[i], r * R) for i, r in enumerate(T[-1][n:-1]) if r]

    assert sum(w for _, w in primal) == sum(w for _, w in dual) == 1
    assert all(w > 0 for _, w in [*primal, *dual]) and all(h for (_, h), _ in dual)
    L = max(H + 1, max(intervals(g)[-1][0] for g in tapes))
    V = [
        [sum(q * cost(g, h, *s) for s, q in primal) for h in range(L + 1)]
        for g in tapes
    ]
    assert max(max(r) for r in V) == R

    # Every restart policy induces one length-H word. The dual only uses stops through H.
    def value(C, i, h):
        g = G[i]
        pay = sum(
            g[c][1] + (k == 0 or C[k - 1] != c) * g[c][0] for k, c in enumerate(C[:h])
        )
        return Q(pay, min(u + v * h for u, v in g))

    lower = {}
    pure = {}
    for C in product(range(3), repeat=H):
        lower[C] = sum(q * value(C, *event) for event, q in dual)
        pure[C] = max(value(C, i, h) for i in range(len(G)) for h in range(1, H + 1))
    assert min(lower.values()) == R
    tight = [C for C, r in lower.items() if r == R]
    assert len(tight) == len(dual) == 7
    # The seven binding equations have nonsingular columns for the seven
    # tight prefixes. All optimal strategies agree on the first five actions.
    E = [[value(C, *event) for C in tight] for event, _ in dual]
    determinant = 1
    for j in range(len(E)):
        k = next(k for k in range(j, len(E)) if E[k][j])
        if j != k:
            E[j], E[k] = E[k], E[j]
            determinant *= -1
        determinant *= E[j][j]
        for k in range(j + 1, len(E)):
            z = E[k][j] / E[j][j]
            E[k] = [x - y * z for x, y in zip(E[k], E[j], strict=True)]
    assert determinant
    return {
        "determinant": str(determinant),
        "ratio": str(R),
        "candidate_pivots": count,
        "stops": H,
        "mix": [[s, str(q)] for s, q in primal],
        "adversary": [[z, str(q)] for z, q in dual],
        "upper": [list(map(str, row)) for row in V],
        "tight": [C for C, r in lower.items() if r == R],
        "deterministic": str(min(pure.values())),
    }


def run(times, inputs):
    live = past(55, "cachegroups")[2:]
    assert len(live) == 24
    records = []
    for ttl in (None, 1, 4):
        lines = [report(G, ttl) for G in (live[:12], live[12:])]
        fits = [optimize([t]) for t in lines]
        i = fits[0]["winner"]
        r, h = ratio(lines[1], fits[0]["options"][i][1], i)
        records.append(
            {
                "ttl": ttl,
                "lines": lines,
                "exact": [intervals(t) for t in lines],
                "fits": fits,
                "held": [str(r), h],
                "both": optimize(lines),
            }
        )
    scenarios = list(chain.from_iterable(r["lines"] for r in records))
    proof = game(scenarios)
    best = optimize(scenarios)
    assert proof["deterministic"] == best["options"][best["winner"]][0]
    return {"records": records, "all": best, "game": proof}
