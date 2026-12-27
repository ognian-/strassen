"""Destructive updates, deletion and table cost in the Hall language."""

from itertools import product
from math import comb

from ..fiftyfour._hall import slots, states
from ..fiftyfour.hallcut import direct


def bits(n):
    return (n - 1).bit_length()


def alphabet(n, m):
    """Complete symmetric coefficients with t=n-f."""
    a = [1] + [0] * n
    B = [0] * (n + 1)
    for f in range(n + 1):
        t = n - f
        for i in range(1, t + 1):
            a[i] += (f + 1) * a[i - 1]
        z = m - n
        k = 1
        h = 0
        for j in range(t + 1):
            h += a[t - j] * k
            k = k * f * (z + j) // (j + 1)
            if not k:
                break
        B[t] = h + int(t >= 2)
    return B


def price(n, m):
    B = alphabet(n, m)
    w = list(map(bits, B))
    lit = comb(m + 1, 2)
    b = bits(lit)
    S = max(w[:n]) + b
    P = [0, b]
    total = [0, lit * w[1]]
    # Restrict to a largest child, counting all tables inside it only once.
    lower = total.copy()
    other = []
    for t in range(2, n + 1):
        P.append(min(max(P[i], w[i] + P[t - i], w[t]) for i in range(1, t)))
        total.append(total[-1] + B[1] * B[t - 1] * w[t])
        trial = [lower[t - i] + B[i] * B[t - i] * w[t] for i in range(1, 1 + t // 2)]
        if min(trial) < trial[0]:
            other.append([t, 1 + trial.index(min(trial))])
        lower.append(min(trial))
    assert S == P[n]
    # The only observed strict improvement uses a second child of length
    # two and a first child containing a join of length two already.
    assert not other or other == [[n, 2]] and n >= 4
    opt_peak = S if not other else max(P[n - 2], w[n - 2] + P[2])
    if other:
        assert lower[-1] == total[n - 2] + B[2] * B[n - 2]
    assert min(B[i] * B[n - i] for i in range(1, n)) == B[1] * B[n - 1]
    return {
        "n": n,
        "m": m,
        "destructive": S,
        "table_minimizer_peak": opt_peak,
        "stream": total[-1],
        "best_store": lower[-1],
        "split": other,
        "last_table": B[1] * B[n - 1],
        "deletable": bits(B[1] ** (n - 1)),
        "alphabet": B if n <= 12 else None,
    }


def updates(m, n, t):
    # A name may be discarded, with the original interval hidden.
    jobs = list(slots(m))
    H = {}
    for x in product(jobs, repeat=t):
        key = direct(x, m, n)
        masks = tuple(direct((e,), m, n) for e in x)
        H.setdefault(key, set()).add(masks)
    assert sum(map(len, H.values())) == alphabet(n, m)[1] ** t
    assert len(H) == alphabet(n, m)[t]
    return [m, n, t, len(H), sum(map(len, H.values())), max(map(len, H.values()))]


def run(times, inputs):
    # Compare against a separately implemented Stirling-number calculation.
    for n in range(2, 12):
        for m in range(n, 21):
            assert alphabet(n, m) == [
                states(m, n, t) + int(t >= 2) for t in range(n + 1)
            ]
    summaries = []
    examples = []
    for n in range(2, 65):
        for m in range(n, 4 * n + 1):
            t = price(n, m)
            if t["split"]:
                summaries.append([n, m])
            if (n == m and n <= 12) or (n, m) in [(4, 8), (5, 7), (5, 10)]:
                examples.append(t)
    for n in (100, 165, 256, 512):
        for m in (n, 2 * n):
            t = price(n, m)
            examples.append(
                {
                    k: bits(v) if k in ("best_store", "stream", "last_table") else v
                    for k, v in t.items()
                }
                | {"unit": "address bits for all three table sizes"}
            )
    return {
        "strict": summaries,
        "examples": examples,
        "update_census": [
            updates(m, n, t)
            for m in range(2, 5)
            for n in range(2, m + 1)
            for t in range(1, n + 1)
        ],
    }
