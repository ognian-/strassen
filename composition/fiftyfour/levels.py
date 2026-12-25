"""Exact level sets by normalized offsets and early residual tests."""

import itertools
from collections import Counter
from fractions import Fraction as Q
from time import perf_counter

from ..fiftythree import spaced
from .common import old


def debt(w):
    m, s = len(w), w.count("1")
    return (1 << m) + spaced.offset(map(int, w)) - 5 * 3**s


def direct(w):
    """Test full integer trajectories without prefix exclusion or pairing."""
    m, s = len(w), w.count("1")
    x = spaced.from_bits(w)
    end = spaced.walk(x, m)[-1]
    out = []
    y = x + 5
    for j in range(s + 1):
        a, b = y - 1, j
        for _ in range(m):
            if a & 1:
                a = 3 * a + 1
                b += 1
            a >>= 1
        if (a, b) == end:
            out.append(j)
        y *= 3
    return out


def allowed(d, t, n, p):
    return 0 <= t <= n and (1 << n) - (1 << t) <= d <= p[t] * ((1 << (n - t)) - 1)


def advance(d, t, p):
    if d & 1:
        return (d - p[t]) // 2, t
    return d // 2, t - 1


def singles(w, p, pair, first):
    m, s = len(w), w.count("1")
    u = debt(w)
    checks = steps = skips = scratch = 0
    levels = []
    for j in range(0, s + 1, 2 if pair else 1):
        t = s - j
        n = m
        d = u
        checks += 1
        if d < (1 << m) + p[t] - (2 << t):
            skips += 1
            continue
        while n:
            checks += 1
            if not allowed(d, t, n, p):
                break
            scratch = max(scratch, (d | p[t]).bit_length())
            d, t = advance(d, t, p)
            steps += 1
            n -= 1
        if (d, t, n) == (0, 0, 0):
            levels.extend([j, j + 1] if pair else [j])
            if first:
                break
    return levels, [checks, steps, skips, scratch]


def pooled(w, p):
    m, s = len(w), w.count("1")
    u = debt(w)
    init = {(u, s - j): [j] for j in range(0, s + 1, 2)}
    capacity = s.bit_length()
    incoming = init
    checks = steps = peak = width = merges = writes = arrivals = 0
    outcomes = []
    distinguishing = None
    for n in range(m, 0, -1):
        nxt = {}
        lose = {}
        active = []
        payload = 0
        for (d, t), v in incoming.items():
            checks += 1
            if not allowed(d, t, n, p):
                continue
            active.append((t, d, v[0]))
            payload += max(1, d.bit_length()) + 2 * capacity + capacity * len(v)
            steps += 1
            key = advance(d, t, p)
            if key in nxt:
                merges += 1
            else:
                nxt[key] = []
                writes += 1
            arrivals += len(v)
            nxt[key].extend(v)
            if t in lose and distinguishing is None:
                z = lose[t]
                if (d ^ z[0]) & 1:
                    distinguishing = [n, t, z[1], v[0], str(z[0]), str(d)]
            lose[t] = d, v[0]
        width = max(width, len(active))
        peak = max(peak, payload)
        incoming = nxt
    for j in incoming.get((0, 0), []):
        outcomes.extend([j, j + 1])
    return sorted(outcomes), {
        "checks": checks,
        "steps": steps,
        "writes": writes,
        "merges": merges,
        "max_width": width,
        "one_front_payload": peak,
        "named_passes": arrivals,
        "first_alias": distinguishing,
    }


def suite(z, times):
    key = z["k"]
    w = z["W"]
    m, s = len(w), w.count("1")
    assert w.startswith("01") and 5 < spaced.heights(w)[0] < 6 and "00" not in w
    p = [3**t for t in range(s + 1)]
    elapsed = []
    a = perf_counter()
    literal = direct(w)
    b = perf_counter()
    elapsed.append(b - a)
    assert [j for j in literal if j <= key] == z["levels"]
    assert all((j ^ 1) in literal for j in literal)
    out = {}
    for paired, first, k in (
        (False, False, "separate"),
        (True, False, "paired"),
        (True, True, "least"),
    ):
        a = perf_counter()
        values, data = singles(w, p, paired, first)
        elapsed.append(perf_counter() - a)
        assert values == (literal[:2] if first else literal)
        out[k] = data
    a = perf_counter()
    values, pool = pooled(w, p)
    elapsed.append(perf_counter() - a)
    times[str(key)] = elapsed
    assert values == literal
    assert pool["steps"] == pool["writes"] + pool["merges"]
    j = literal[0]
    q = spaced.heights(w)[0] - 5

    # Count the physical length including the prescribed prefix on both clocks.
    def clocks(k):
        return [11 + 3 * k + m, 16 + 5 * k + m + s]

    scales = [
        (
            k,
            *clocks(k),
            (Q(1024, 81) * Q(8, 9) ** k * q).numerator.bit_length()
            - (Q(1024, 81) * Q(8, 9) ** k * q).denominator.bit_length(),
        )
        for k in literal
    ]
    assert spaced.lift(w, j, j) == z["minimum"]
    endpoints = spaced.lift(w, literal[-1], j)
    return {
        "seed": key,
        "length": m,
        "weight": s,
        "levels": literal,
        "measure": out,
        "pool": pool,
        "power_bits": sum(v.bit_length() for v in p),
        "path": scales,
        "largest_start_and_minimum": endpoints,
        "least_gap": z["minimum"][-1],
        "tariffs": [
            [b, [k for k in literal if (Q(1024, 81) * Q(8, 9) ** k * q) * 2**b <= 1]]
            for b in (0, 8, 32, 128, 256, 512)
        ],
    }


def small():
    hist = Counter()
    first = {}
    for n in range(2, 20):
        p = [3**j for j in range(n + 1)]

        def gen(w, n=n):
            if len(w) == n:
                yield w
            else:
                yield from gen(w + "1")
                if w.endswith("1"):
                    yield from gen(w + "0")

        for w in gen("01"):
            q, M = spaced.heights(w)
            if not (M <= 10 and 5 < q < 6):
                continue
            u = direct(w)
            x, _ = singles(w, p, True, False)
            assert x == u
            gaps = sum(a + 1 != b for a, b in itertools.pairwise(u))
            hist[n, len(u), gaps] += 1
            first.setdefault(gaps, (w, u))
    return [sorted(hist.items()), sorted(first.items())]


def run(times, inputs):
    result = [suite(v, times) for v in old("spaced")["examples"]]
    return {"paths": result, "short": small()}
