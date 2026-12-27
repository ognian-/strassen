"""One query in a public interval. Exact minimax losses at all alphabet sizes."""

from functools import lru_cache
from itertools import product

from ..fiftyfour.dateadvice import D, packets
from ..fiftyfour.datefront import commands, intervals, points
from ..fortyseven.common import past

CUTS = range(6, 18)
WINDOWS = [(1, 0), *((a, b) for a in CUTS for b in CUTS if a <= b)]
FULL = (1 << len(D)) - 1
MODEL = {"free": 0, "bit": "bit", "one": 1, "all": 64}


def maximal(items):
    result = []
    for mask, cmd in sorted(items.items(), key=lambda x: -x[0].bit_count()):
        if mask and not any(mask & q == mask for q, _ in result):
            result.append((mask, cmd))
    return result


def solution(masks):
    # Cover all requests or allow the issuer to sacrifice one workload.
    @lru_cache(None)
    def opt(rem, drop):
        if not rem:
            return []
        bit = rem & -rem
        opts = [[m, *opt(rem & ~m, drop)] for m in masks if m & bit]
        if drop:
            opts.append(opt(rem ^ bit, False))
        return min(opts, key=len) if opts else [0] * 100

    return [opt(FULL, False), opt(FULL, True)]


def asks(W, causal, price):
    # Restrict the admissible command set *before* optimising advice.
    change = bool(price)

    @lru_cache(None)
    def table(j):
        return [
            (c, v)
            for c, v in commands(W, causal, price, change, [j] if j else [])
            if c[0] == j
        ]

    levels = sorted({x for j in [0, *CUTS] for _, v in table(j) for x in v})

    @lru_cache(None)
    def bucket(i, j):
        t = levels[i]
        m = {}
        for c, v in table(j):
            k = sum(1 << d for d, x in enumerate(v) if x <= t)
            m[k] = c
        return maximal(m)

    @lru_cache(None)
    def best(i, window):
        a, b = window
        m = dict(
            maximal({k: c for j in [0, *range(a, b + 1)] for k, c in bucket(i, j)})
        )
        return m, solution(tuple(m))

    def search(window, q, drop):
        lo, hi = -1, len(levels) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if len(best(mid, window)[1][drop]) <= q:
                hi = mid
            else:
                lo = mid
        T, S = best(hi, window)
        answer = []
        rem = FULL
        for m in S[drop]:
            cmd = T[m]
            billed = dict(table(cmd[0]))[cmd]
            G = [d for d in D if (m & rem) >> (d - 6) & 1]
            assert G and max(billed[d - 6] for d in G) <= levels[hi]
            answer.append([list(cmd), G])
            rem &= ~m
        assert rem.bit_count() <= drop and len(answer) <= q
        lower = len(best(lo, window)[1][drop]) if lo != -1 else 100
        assert lower > q
        return levels[hi], answer, lower

    return search


def summarize(W, causal, price):
    search = asks(W, causal, price)
    out = []
    for drop in (False, True):
        allcosts = [[search(w, q, drop)[0] for q in range(1, 14)] for w in WINDOWS]
        widths = []
        for q, vals in enumerate(zip(*allcosts, strict=True), 1):
            optimal = vals[WINDOWS.index((6, 17))]
            works = [a == optimal for a in vals]
            assert min(vals) == optimal
            good = [
                any(
                    t
                    for t, (a, b) in zip(works, WINDOWS, strict=True)
                    if b - a + 1 == w
                )
                for w in range(13)
            ]
            star = [
                all(
                    t
                    for t, (a, b) in zip(works, WINDOWS, strict=True)
                    if b - a + 1 == w
                )
                for w in range(13)
            ]
            h, g = good.index(True), star.index(True)
            assert all(star[g:]) and all(good[h:])
            first = next(
                k for k, (a, b) in enumerate(WINDOWS) if b - a + 1 == h and works[k]
            )
            w = WINDOWS[first]
            _, cmd, low = search(w, q, drop)
            fail = [
                list(window)
                for ok, window in zip(works, WINDOWS, strict=True)
                if not ok and window[1] - window[0] + 1 == g - 1
            ]
            widths.append([optimal, h, g, list(w), cmd, low, fail])
        out.append([widths, allcosts])
    return out


def raw(W, t, a, b):
    # Direct formula for arbitrary interval loss tolerances.
    data = intervals(W, t)
    p = len(points(data))
    if b < a:
        return p
    return max((p + 1) // 2, len(points(data[: a - 5])), len(points(data[b - 5 :])))


def run(times, inputs):
    # Replay the 2736 original distinct physical evaluations.
    _, _, fixed = packets()
    assert fixed == past(54, "dateadvice")["instances"]
    W = [v[-1] for v in fixed]
    prior = past(54, "datefront")["protocols"]
    panels = {}
    for causal, model in product((False, True), MODEL):
        key = ("current_" if causal else "advance_") + model
        panels[key] = z = summarize(W, causal, MODEL[model])
        old = (
            ("causal" if model == "free" else "right_now" if model == "one" else None)
            if causal
            else model
        )
        if old:
            assert [v[0] for v in z[0][0]] == [v[1] for v in prior[old]]
        if model == "one":
            assert z[0][1][WINDOWS.index((11, 11))] == [
                v[1] for v in prior["public_now" if causal else "public"]
            ]
        if model == "free":
            for (a, b), fees in zip(WINDOWS, z[0][1], strict=True):
                if not causal:
                    for q, t in enumerate(fees, 1):
                        assert raw(W, t, a, b) <= q and (
                            not t or raw(W, t - 1, a, b) > q
                        )
                bound = (
                    0
                    if b < a
                    else min(b - a + 1, (19 - a) // 2)
                    if causal
                    else min(6, b - 5, 18 - a)
                )
                assert fees.index(0) + 1 == 13 - bound
    return {"windows": [list(v) for v in WINDOWS], "models": panels}
