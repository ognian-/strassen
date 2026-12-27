"""Public expiry flags, charged pending quotes, and an unknown endpoint."""

from fractions import Fraction


def tariff(n, k, p, d=100):
    # At most k flags in n steps. The predecessor quote costs p, the
    # fallback d. Choosing the latter before the flag means no pending
    # quote. The fallback can include a deliberate blind choice.
    def benchmark(t, j):
        return min(t * d, t * p + j * d)

    value = {}
    action = {}
    robust = {}
    for t in range(n, -1, -1):
        for j in range(min(t, k) + 1):
            if t == n:
                value[t, j] = -benchmark(t, j)
                robust[t, j] = 0
                continue

            def step(issue, flag, *, stop=False, t=t, j=j):
                state = t + 1, j + flag
                cost = p * issue + (1 - issue + flag * issue) * d
                if stop:
                    return cost + max(-benchmark(*state), value[state])
                return cost + robust[state]

            controls = range(1 + int(j < k))
            robust[t, j] = min(max(step(a, f) for f in controls) for a in range(2))
            value[t, j], action[t, j] = min(
                (max(step(a, f, stop=True) for f in controls), a) for a in range(2)
            )
            assert robust[t, j] == benchmark(n - t, min(k - j, n - t))
    return robust[0, 0], value[0, 0], action


def run(times, inputs):
    # Grid in integer ms for the 100 ms fallback. Include the exact
    # break-even fee and each adjacent integer.
    n, k = 5, 2
    table = []
    for p in range(121):
        w, v, a = tariff(n, k, p)
        table.append([p, w, v, *[a[s] for s in sorted(a)]])
    return {
        "n": n,
        "k": k,
        "threshold": str(Fraction(n - k, n)),
        "order": sorted(a),
        "ms": table,
    }
