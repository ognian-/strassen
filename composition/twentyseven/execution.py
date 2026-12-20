"""Online calendar with no end signal, evaluated on every possible horizon."""

from itertools import product
from random import Random
from time import perf_counter
from ..twentysix.execution import stream, x, evaluate, population
from .common import get


def score(r, s, h):
    use = [i for i in s if i < h]
    before = [j for j in r["switches"] if j < h]
    gaps = [next((i for i in use if i >= j), h) - j for j in before]
    blocks = [
        (i, j)
        for i, j in zip(before, before[1:] + [h])
        if not any(i <= a < j for a in use)
    ]
    evicted = sum(j > i + 1 for i, j in zip(use, use[1:]))
    v = evaluate(dict(r, batches=r["batches"][:h]), use)
    return [
        v[0],
        sum(gaps),
        len(blocks),
        sum(t[2] for i, j in blocks for t in r["batches"][i:j]),
        evicted,
        evicted * r["training"],
        int(h - 1 in use),
    ]


def fit(rows, loss, warm, protect):
    # A probe at i takes effect immediately. In a realized prefix its
    # segment stops at j or at the unannounced end, whichever comes first.
    def cost(i, j):
        z = 0
        for r in rows:
            a = r["batches"]
            for h in range(max(18, i + 1), 25):
                end = min(j, h)
                z += sum(a[i][:2]) if i >= 0 else 0
                z += sum(t[3 if i >= 0 and a[i][-1] else 2] for t in a[max(0, i) : end])
                if 0 <= i < j - 1 and j < h:
                    z += warm * r["training"]
                if loss:
                    p = [x for x in r["switches"] if x < h]
                    z += loss * sum(
                        t[2]
                        for start, k in zip(p, p[1:] + [h])
                        if i < start and k <= end
                        for t in a[start:k]
                    )
        return z

    dp = {-1: (7 * sum(r["training"] for r in rows), [])}
    for j in range(25):
        dp[j] = min(
            (v + cost(i, j), s + ([j] if j < 24 else []))
            for i, (v, s) in dp.items()
            if not protect or j <= 17 or i == j - 1
        )
    v, s = dp[24]
    assert v == sum(
        t[0] + loss * t[3] + warm * t[5]
        for r in rows
        for t in (score(r, s, h) for h in range(18, 25))
    )
    return v, s


def run(times, inputs):
    panel = get("execution")
    t = perf_counter()
    learned = {
        f"{loss}/{warm}/{keep}": fit(panel["streams"], loss, warm, keep)
        for loss, warm in [(0, 0), (1, 0), (1, 1), (1, 4)]
        for keep in (0, 1)
    }
    times["train"] = perf_counter() - t
    policies = {k: s for k, (v, s) in learned.items()}
    for key, v in panel["policies"].items():
        if key.startswith("protected/"):
            policies[key] = v
    table = get("calibration", x.ARCHIVE)
    g, roots, _ = x.graph()
    menus = [
        ("late", "box"),
        ("shift", "box"),
        ("box", "late"),
        ("shift", "late"),
        ("late", "mixed"),
        ("mixed", "shift"),
    ]
    fresh = []
    seen = set()
    for j, ((a, b), w) in enumerate(list(product(menus, [256, 1024])) * 2):
        seed = 27001 + j
        timing = times[seed] = {}
        r = stream(seed, a, b, w, g, roots, table, seen, timing)
        rng = Random(seed)
        r["end"] = 18 + (j * 5 % 7)
        sample = [population(rng, a, w) for _ in range(16)]
        t = perf_counter()
        for s in policies.values():
            for i, k in zip(s, s[1:]):
                if k > i + 1:
                    assert x.train(g, roots, sample, table) == r["order"]
        timing["rebuild"] = perf_counter() - t
        fresh.append(r)

    def tally(s, h):
        return list(map(sum, zip(*(score(r, s, h or r["end"]) for r in fresh))))

    return dict(
        control=panel["holdout"],
        fits=learned,
        streams=fresh,
        tuples=len(seen),
        policies=policies,
        results={
            k: [tally(s, h) for h in [0, *range(18, 25)]] for k, s in policies.items()
        },
    )
