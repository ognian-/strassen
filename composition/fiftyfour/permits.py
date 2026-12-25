"""Price a public sequence of different batch capacities on the same histories."""

from itertools import accumulate, combinations_with_replacement
from math import comb

from .concurrent import START, answer, endpoint

COST = [sum(2**j * comb(25, j) for j in range(1, k + 1)).bit_length() for k in range(8)]


def profiles():
    # Speeds beyond nine rounds or costs above 63 and 42 respectively
    # are already dominated by uniform capacities.
    for h in range(1, 10):
        for v in combinations_with_replacement(range(1, 8), h):
            if sum(COST[k] for k in v) <= 63:
                yield v


def cap(v):
    return tuple(sum(min(t, x) for x in v) for t in range(1, 8))


def fits(a, b):
    return all(x <= y for x, y in zip(a, b, strict=True))


def fixed(v, p):
    # Assign the highest remaining capacities to each successive coordinate.
    w = [[] for _ in v]
    for s, i, j in zip("adnuxyc", START, p, strict=True):
        left = sorted(range(len(w)), key=lambda b: len(w[b]) - v[b])
        for r in left[: abs(i - j)]:
            w[r].append(s + ("+" if i < j else "-"))
    assert all(len(x) <= k for x, k in zip(w, v, strict=True))
    return w


def run(times, inputs):
    # Any schedule whose address bill is <=63 has total capacity <=15.
    bank = list(profiles())
    limit = max(sum(p) for p in bank)
    H = max(map(len, bank))
    store = {}

    def submit(key, j, p, steps):
        if sum(steps) > limit:
            return
        z = (key, j, tuple(sorted(steps, reverse=True)))
        store.setdefault(z, p)

    for key in (0, 1):
        for j in range(key, H + key):
            d = j + 1 - key
            submit(key, j, START[:-1] + (-d,), [0] * 6 + [d])
    seen, _, _ = endpoint(H, submit)
    R = {}
    for (key, j, steps), p in store.items():
        z = tuple(accumulate(steps))
        row = R.setdefault((key, j), {})
        if any(fits(b, z) for b in row):
            continue
        row = {r: q for r, q in row.items() if not fits(z, r)}
        row[z] = p
        R[key, j] = row
    result = []
    hist = []
    for key in (0, 1):
        best = 100
        for h in range(1, H + 1):
            values = []
            for v in bank:
                if len(v) != h:
                    continue
                B = cap(v)
                selected = [
                    (j, next((p for r, p in R[key, j].items() if fits(r, B)), None))
                    for j in range(key, 32)
                ]
                count = sum(p is not None for j, p in selected)
                price = sum(COST[k] for k in v)
                hist.append((key, v, price, min(32, count + 1)))
                if count >= 31:
                    values.append((price, v, selected))
            if not values:
                continue
            val, v, choices = min(values)
            if val >= best:
                continue
            best = val
            checks = []
            responses = [[] for _ in range(32)]
            for j, p in choices:
                if p is None:
                    continue
                w = fixed(v, p)
                for i in range(32):
                    d, b = answer(i, w)
                    responses[i].append(
                        (
                            d,
                            b
                            if isinstance(b, str)
                            else ((b > 0) - (b < 0) if key else int(bool(b))),
                        )
                    )
                checks.append([j, w])
            assert len({tuple(r) for r in responses}) == 32
            result.append(
                [key, h, val, v, [u for price, u, p in values if price == val], checks]
            )
    return {
        "bits": COST,
        "limit": limit,
        "seen": seen,
        "distinct": len(store),
        "reduced": sum(map(len, R.values())),
        "front": result,
        "cases": hist,
    }
