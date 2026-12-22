"""Up to three alternative letters on the actual clock. Train on separate depth families."""

from collections import defaultdict
from math import ceil, log

from ..thirtyone.attachments import held, next_step, spine, step
from .common import get


def options(y, k, H, limit, edits=(), start=0, D=0, budget=3):
    for j in range(start, k - 1):
        if D + 2 * (k - j) > H:
            return
        if len(edits) < budget:
            x, a = next_step(y, False, 1)
            yield from options(x, k, H, limit, edits + (j,), j + 1, D + a, budget)
        y, a = next_step(y, False)
        D += a
    x, a = next_step(y, True)
    if D + a <= H and x < limit:
        yield D + a, x, edits
    while len(edits) < budget and D + a + 6 <= H:
        x = 64 * x + 21
        a += 6
        if x >= limit:
            break
        yield D + a, x, edits + (k - 1,)


def cohorts(k, t, low=5, budget=3):
    q = 3**t
    H = ceil(10.46 * log(q)) + 7
    pool = defaultdict(dict)

    # The last-letter menu is nested between greedy and interior
    # deviations. Store the cheapest menu containing this address.
    def priority(idx):
        return (len(idx), idx != (k - 1,), idx)

    for v in range(low, 3**k, 2):
        if v % 3 == 0:
            continue
        x = v
        L = 0
        while x != 1 and L <= H - 2 * k:
            x, a = step(x)
            L += 1 + a
        if x != 1 or L + 2 * k > H:
            continue
        for d, y, j in options(v, k, H - L, 6 * q, budget=budget):
            g = pool[d, L]

            if v not in g or priority(j) < priority(g[v][1]):
                g[v] = (y, j)
    return pool


def scan(data, k, t):
    from ..thirtyone.attachments import compare

    one = {
        key: {v: (x, e[0] if e else -1) for v, (x, e) in g.items() if len(e) < 2}
        for key, g in data.items()
    }
    scans = compare(one, k, t)
    assert [len(r["rows"]) for r in scans] == [82, 123, 560] and scans[-1][
        "half"
    ] == 153
    assert len(one[39, 69]) == 519
    outcomes = []
    for (d, L), g in data.items():
        rank = len(set(held(g, L // 2)[-1]))
        outcomes.append([d, L, len(g), rank, len(one[d, L])])
    front = []
    for r in sorted(outcomes, key=lambda r: (-r[2], -r[3], r[0], r[1])):
        if front and r[3] <= front[-1][3]:
            continue
        front.append(r)
    examples = []
    for d, L, *_ in front + [
        next(r for r in outcomes if r[:2] == [j, m])
        for j, m in [(39, 69), (40, 77), (40, 82)]
    ]:
        rows = []
        for v, (x, e) in data[d, L].items():
            path = spine(x)
            assert (
                path[v] == d
                and path[1] == d + L
                and list(path)[k] == v
                and x % 6 == 3
                and x < 6 * 3**t
            )
            rows.append([x, v, e])
        examples.append([d, L, rows, [len(set(x)) for x in held(data[d, L], L)]])
    return dict(front=front, cuts=sorted(outcomes), witness=examples)


def rates(m):
    """First letter to modulus 3m, second to m. Round all series upwards."""

    def kernels(r):
        return {
            y: [
                (a + 1, ((y << a) - 1) // 3 % r)
                for a in range(1, 2 * r + 1)
                if (y << a) % 9 in (4, 7)
            ]
            for y in range(3 * r)
            if y % 3
        }

    first, second = kernels(3 * m), kernels(m)
    base = [x for x in range(m) if x % 3]
    scale = 10**14

    def trial(rate):
        # lambda^-d/(1-lambda^-period) in a rational upper enclosure
        def coeff(mul):
            period = 2 * mul
            return [
                (scale * 10000**d * rate**period - 1)
                // (rate**d * (rate**period - 10000**period))
                + 1
                for d in range(period + 2)
            ]

        a, b = coeff(3 * m), coeff(m)

        def pair(w):
            h = {i: sum(w[j] * b[c] for c, j in row) for i, row in second.items()}
            out = {i: 0 for i in base}
            for i, row in first.items():
                out[i % m] = max(out[i % m], sum(h[j] * a[c] for c, j in row))
            return out, h

        w = dict.fromkeys(base, 10**9)
        for _ in range(55):
            h, _ = pair(w)
            top = max(h.values())
            w = {i: round(v * 10**10 / top) for i, v in h.items()}
        h, s = pair(w)
        if all(h[i] <= scale**2 * w[i] for i in base):
            # For odd numbers of letters one extra letter suffices.
            return dict(
                m=m,
                rate=rate,
                weights=sorted(w.items()),
                one=max((v + scale - 1) // scale for v in s.values()),
            )

    lo, hi = 12000, 13800
    ans = trial(hi)
    assert ans
    while hi > lo + 1:
        x = (hi + lo) // 2
        y = trial(x)
        if y:
            hi, ans = x, y
        else:
            lo = x
    return ans


def run(times, inputs):
    panel = cohorts(11, 17)
    earlier = get("attachments")["scan"]
    for d, L, n, r, _ in earlier["cuts"]:
        roots = [v for v, (y, e) in panel[d, L].items() if len(e) <= 2]
        assert len(roots) == n and len(set(held(roots, L // 2)[-1])) == r
    return dict(scan=scan(panel, 11, 17), rates=[rates(m) for m in (9, 27, 81)])
