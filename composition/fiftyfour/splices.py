"""A marked position, a late deletion and a new scan of the actual bits."""

from collections import Counter, defaultdict
from functools import cache

from ._sender import PILOT, WIDTHS, channel, schedules


def remove(w, j):
    return ((w >> (j + 1)) << j) | (w & ((1 << j) - 1))


def insert(w, j, b):
    return ((w >> j) << (j + 1)) | (b << j) | (w & ((1 << j) - 1))


def split(w, j):
    return w >> j, w & ((1 << j) - 1)


def tag(words, n, m, j, kind):
    labels = {}
    origins = defaultdict(list)
    for w in words:
        d = remove(w, j)
        r = w % m
        x = w >> j & 1
        if kind == "insert":
            h, s = split(w, j)
            z = insert(w, j, 0) % m
            assert z == (2 * r - s) % m == (r + (h << j)) % m
            assert insert(w, j, 1) % m == (z + (1 << j)) % m
        else:
            h, s = split(d, j)
            z = d % m
            assert (2 * z) % m == (r - (x << j) + s) % m
            assert z == (r - ((x + h) << j)) % m
        key = (r, x) if kind == "revealed" else r
        labels[w] = z
        origins[key].append(w)
    return origins, labels


def reads(words, n, m, j, kind):
    origin, labels = tag(words, n, m, j, kind)
    peak = max(len({labels[w] for w in W}) for W in origin.values())
    trials = 0
    count = 0
    bill = 0
    robust = 0
    hardest = None
    for key, W in origin.items():
        by = defaultdict(int)
        for i, w in enumerate(W):
            by[labels[w]] |= 1 << i
        forced = [by[labels[w]] for w in W]
        if len(by) <= 1:
            continue

        def solve(W, forced):
            masks = [sum((w >> i & 1) << t for t, w in enumerate(W)) for i in range(n)]

            @cache
            def price(A, h):
                if not A & ~forced[(A & -A).bit_length() - 1]:
                    return 0
                t = A.bit_count()
                if (
                    not h
                    or t > 1 << h
                    and all((A & F).bit_count() <= 1 for F in forced)
                ):
                    return 10**8
                best = 10**8
                for B in masks:
                    if not A & B or not A & ~B:
                        continue
                    a = t + price(A & B, h - 1)
                    if a >= best:
                        continue
                    best = min(best, a + price(A & ~B, h - 1))
                return best

            F = (1 << len(W)) - 1
            by_depth = []
            for h in range(n + 1):
                p = price(F, h)
                if p < 10**8:
                    by_depth = [h, p]
                    break
            c = price.cache_info().currsize
            price.cache_clear()
            return *by_depth, c

        d, p, c = solve(W, forced)
        trials += c
        count += 1
        bill += p
        if d > robust:
            robust = d
            hardest = key
    return [peak, robust, bill, count, trials, hardest]


def response(W, n, m):
    empty = Counter(w % m for w in W)
    cuts = []
    for kind in ("insert", "hidden", "revealed"):
        vs = []
        for j in range(n + (kind == "insert")):
            z, y = tag(W, n, m, j, kind)
            sizes = [len({y[x] for x in v}) for v in z.values()]
            vs.append([max(sizes), sum(sizes)])
        cuts.append(vs)
    signatures = [(w % m, *(remove(w, j) % m for j in range(n))) for w in W]
    other = [(w % m, *(insert(w, j, 0) % m for j in range(n + 1))) for w in W]
    if m % 2 and m > 1:
        assert len(set(W)) == len(set(signatures)) == len(set(other))
    return [
        len(empty),
        max(empty.values()),
        len(set(signatures)),
        len(set(other)),
        cuts,
    ]


def first(m, kind):
    # Shortest witness over all widths, with and without the old digit.
    if m == 2 or (kind == "insert" and m & (m - 1) == 0):
        return None
    for n in range(1, 21):
        for j in range(1, n - (kind != "insert")):
            z, y = tag(range(1 << n), n, m, j, kind)
            for group in z.values():
                a = group[0]
                b = next((x for x in group if y[x] != y[a]), None)
                if b is not None:
                    return [n, j, a, b, y[a], y[b]]
    raise AssertionError("no obstruction")


def census():
    states = []
    for seq in schedules():
        for s in (seq, seq[::-1]):
            W = tuple(channel(s)[0].values())
            states.append([s, *response(W, 11, 9)])
    return states


def run(times, inputs):
    panel = []
    for k in WIDTHS:
        for x in (-1, 0, 1):
            m = (1 << k) - x
            data = response(list(range(2048)), 11, m)
            ex = (
                [first(m, b) for b in ("insert", "hidden", "revealed")] if m > 1 else []
            )
            panel.append([k, x, m, *data, ex])
    prices = {}
    for s, W in (
        ("complete", range(2048)),
        (PILOT, tuple(channel(PILOT)[0].values())),
        (PILOT[::-1], tuple(channel(PILOT[::-1])[0].values())),
    ):
        prices[s] = [
            [kind, [reads(W, 11, 9, j, kind) for j in range(11 + (kind == "insert"))]]
            for kind in ("insert", "hidden", "revealed")
        ]
    return {"whole": panel, "physical": census(), "rescans": prices}
