"""Online calendar with no end signal, evaluated on every possible horizon."""

from itertools import product
from random import Random
from time import perf_counter

from ..twentysix.execution import evaluate, population, stream, x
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
    # Every path ending at the same probe has identical remaining options.
    def arc(i, j, h):
        if i >= h:
            return 0
        total = 0
        for r in rows:
            a = r["batches"]
            end = min(j, h)
            total += sum(a[i][:2]) if i >= 0 else r["training"]
            total += sum(t[3 if i >= 0 and a[i][-1] else 2] for t in a[max(0, i) : end])
            if 0 <= i < j - 1 and j < h:
                total += warm * r["training"]
            p = [x for x in r["switches"] if x < h]
            total += loss * sum(
                t[2]
                for start, k in zip(p, p[1:] + [h])
                if i < start and k <= end
                for t in a[start:k]
            )
        return total

    H = range(18, 25)
    front = {-1: [((0,) * 7, [])]}
    for j in range(25):
        options = []
        for i, points in front.items():
            if protect and j > 17 and i < j - 1:
                continue
            d = [arc(i, j, h) for h in H]
            for costs, s in points:
                options.append(
                    (
                        tuple(x + y for x, y in zip(costs, d)),
                        s + ([j] if j < 24 else []),
                    )
                )
        q = []
        for costs, s in sorted(options):
            if not any(all(x <= y for x, y in zip(c, costs)) for c, _ in q):
                q.append((costs, s))
        front[j] = q
    oracle = list(map(min, zip(*(t[0] for t in q))))

    def compare(t):
        v, s = t
        return max(x - y for x, y in zip(v, oracle)), sum(v), s

    best = min(q, key=compare)
    for v, s in q:
        assert list(v) == [
            sum(
                t[0] + loss * t[3] + warm * t[5] for r in rows for t in [score(r, s, h)]
            )
            for h in H
        ]
    return dict(
        frontier=q,
        oracle=oracle,
        sizes=[len(t) for t in front.values()],
        best=compare(best),
    )


def run(times, inputs):
    panel = get("execution")
    t = perf_counter()
    learned = {
        f"{loss}/{warm}/{keep}": fit(panel["streams"], loss, warm, keep)
        for loss, warm in [(0, 0), (1, 0), (1, 1), (1, 4)]
        for keep in (0, 1)
    }
    times["train"] = perf_counter() - t
    policies = {k: t["best"][2] for k, t in learned.items()}
    for key, v in panel["policies"].items():
        if key in policies:
            policies["mean/" + key] = v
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
        seed = 28001 + j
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
        control=panel["results"],
        fits=learned,
        streams=fresh,
        tuples=len(seen),
        policies=policies,
        results={
            k: [tally(s, h) for h in [0, *range(18, 25)]] for k, s in policies.items()
        },
    )
