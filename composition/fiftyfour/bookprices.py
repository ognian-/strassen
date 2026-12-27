"""Independent residual envelopes, weighted gains and the price of an address."""

from collections import Counter
from hashlib import sha256
from math import comb
from time import perf_counter

import numpy as np

from ._bookcodec import (
    NAMES,
    Reader,
    aligned,
    canonical,
    codes,
    correction,
    fit,
    training,
    values,
)
from ._booksearch import accelerator, optimize, write
from ._files import source, variants


def layers(t, e):
    if t < 1:
        return 0
    return (1 << (t // 2)) if e == 1 else (2 << ((t - 1) // 2)) - 1


def envelope(row, model, e, reflect=False):
    """Scatter the clipped integer translates independently of the C++ scan."""
    v = np.asarray(values(row, model.learned))
    widths = np.asarray([len(s) for s, *_ in codes(row)])
    maxbits = 16 - int(widths.min())
    assert maxbits <= 12
    table = canonical(model.named, model.depths)
    # |d| >=65 costs at least 14 bits unless explicitly named.
    candidates = set(range(-64, 65))
    if e == 2:
        candidates.update(model.named)
    counts = Counter(map(int, widths))
    best = np.full(65536, 17, dtype=np.int16)
    ties = np.ones_like(best)
    ambient = 0
    for d in sorted(candidates):
        b = len(correction(e, table, -d if reflect else d))
        if b > maxbits:
            continue
        ambient += sum(n * max(0, 16 - w - b) for w, n in counts.items())
        x = v + d
        present = (x >= 0) & (x < 65536) & (widths + b <= 16)
        x = x[present]
        cost = 1 + widths[present] + b
        # Book values are distinct, hence a single translate has no collisions.
        ties[x] = np.where(cost < best[x], 1, ties[x] + (cost == best[x]))
        best[x] = np.minimum(best[x], cost)
    gain = 17 - best
    total = int(gain.sum())
    assert total <= ambient <= 32768
    if e != 2:
        limit = 24576 if e == 1 else 20480
        assert ambient <= limit
        assert ambient == sum(
            n * sum(layers(m, e) for m in range(1, 16 - w)) for w, n in counts.items()
        )
    return gain, ties, ambient


def census(lib):
    src = np.arange(65536, dtype=">u2").tobytes()
    freq = tuple((x, 1) for x in range(65536))
    summary = {}
    for row, name in enumerate(NAMES, 1):
        m = fit(freq, row)
        z = []
        for e in range(3):
            q = optimize(lib, src, row, e, m)
            data, bill = write(src, q, 0, 1)
            assert Reader(data).decode() == src
            gain, ties, ambient = envelope(row, m, e)
            u = q.choices[::2, 1, :]
            assert np.array_equal(u[:, 1], 17 - gain) and np.array_equal(u[:, 2], ties)
            excess = u[:, 3] - u[:, 1]
            assert excess.min() >= 0
            z.append(
                {
                    "body": int(u[:, 1].sum()),
                    "cold": len(data),
                    "bill": bill,
                    "digest": sha256(data).hexdigest(),
                    "ties": dict(sorted(Counter(map(int, ties)).items())),
                    "layers": [
                        int(np.sum(gain >= j)) for j in range(1, int(gain.max()) + 1)
                    ],
                    "ambient": ambient,
                    "nearest": [int(excess.sum()), int((excess > 0).sum())],
                }
            )
        summary[name] = z
    return summary


def pointwise(data):
    words = np.frombuffer(data[: len(data) // 2 * 2], dtype=">u2")
    n = np.bincount(words, minlength=65536)
    return n, np.sort(n)


def moments(profile, histogram):
    gain, upper, lower = profile
    freq, ranked = histogram
    a = int(freq @ gain)
    b = int(ranked @ upper)
    c = int(ranked @ lower)
    assert c <= a <= b
    return [c, a, b]


def matching(weights, m):
    """Unrestricted path optimum with a checked extension to m non-neighbours."""
    places = np.flatnonzero(weights).tolist()
    optimum = [(0, 0)]
    for j, x in enumerate(places):
        i = j - int(j > 0 and places[j - 1] + 1 == x)
        value, count = optimum[i]
        optimum.append(max(optimum[-1], (value + int(weights[x]), count - 1)))
    assert -optimum[-1][1] <= m
    j = len(places)
    chosen = set()
    while j:
        if optimum[j] == optimum[j - 1]:
            j -= 1
            continue
        x = places[j - 1]
        chosen.add(x)
        j -= 1 + int(j >= 2 and places[j - 2] + 1 == x)
    for x in range(len(weights)):
        if len(chosen) == m:
            break
        if x - 1 not in chosen and x + 1 not in chosen:
            chosen.add(x)
    points = np.array(sorted(chosen), dtype=np.int32)
    assert len(points) == m and (np.diff(points) >= 2).all()
    assert weights[points].sum() == optimum[-1][0]
    return optimum[-1][0], -optimum[-1][1], points


def orientations(freq):
    # Analytic sensitivity only, never substitute a test-optimized book.
    m = len(freq) // 8
    forward = 2 * freq[:-1] + freq[1:]
    backward = 2 * freq[1:] + freq[:-1]
    both = forward[1:] + backward[:-1]
    fields = []
    assignments = sha256()
    for w, start in (
        (forward, 0),
        (backward, 1),
        (forward[1:], 1),
        (backward[:-1], 1),
        (both, 1),
    ):
        value, count, sites = matching(w, m)
        fields.extend((value, count))
        assignments.update((sites + start).astype(">u2").tobytes())
    assert fields[4] + fields[6] >= fields[8]
    return [*fields, assignments.hexdigest()]


def weighted():
    # The reflected flag is an analytic sensitivity check only. Never select it.
    out = {}
    static = {}
    for g in range(1, 18):
        train = tuple(training(source(0, g)).items())
        sample = {
            f"{t}.{g}.{variant}": pointwise(source(t, g, variant))
            for t in (2, 3)
            for variant in variants(g)
        }
        for k, (freq, _) in sample.items():
            out[k] = {
                "words": int(freq.sum()),
                "largest_atom": int(freq.max()),
                "orientation": orientations(freq),
                "rows": {},
            }
        for row, name in enumerate(NAMES, 1):
            m = fit(train, row)
            for k in sample:
                out[k]["rows"][name] = []
            for e, reflect in ((0, False), (1, False), (1, True), (2, False)):
                key = (row, e, reflect)
                if key not in static:
                    score = envelope(row, m, e, reflect)[0].astype(np.int64)
                    ascending = np.sort(score)
                    profile = (score, ascending, ascending[::-1])
                    if e != 2 and row != 15:
                        static[key] = profile
                else:
                    profile = static[key]
                for k, h in sample.items():
                    out[k]["rows"][name].extend(moments(profile, h))
    return out


def prefix_lengths(q, n):
    # Prefix costs on the same records, independent of the suffix DP.
    lengths = np.arange(n + 1)
    fixed = []
    for j, w in enumerate((1, 2, 4)):
        totals = q.choices[: n - w + 1 : w, j, 1].cumsum()
        fixed.append(np.r_[0, totals][lengths // w] + (lengths % w) * 8)
    mixed = [0]
    cost = memoryview(q.choices)
    for i in range(1, n + 1):
        mixed.append(
            min(
                mixed[i - w] + cost[i - w, j, 1] + width
                for j, w, width in ((0, 1, 2), (1, 2, 2), (2, 4, 1))
                if i >= w
            )
        )
    best = 6 + len(aligned(q.setup())) + (np.minimum.reduce([*fixed, mixed]) + 7) // 8
    assert best[-1] == min(q.totals(0, j)[0] for j in range(4))
    return best


def thresholds(diff):
    positive = np.flatnonzero(diff > 0)
    return {
        "first": int(positive[0]) if len(positive) else None,
        "stable": int(np.flatnonzero(diff <= 0)[-1] + 1) if diff[-1] > 0 else None,
        "full_margin": int(diff[-1]),
        "ties": int(np.sum(diff == 0)),
        "wins": len(positive),
    }


def recovery(lib):
    out = {}
    for g in (4, 9):
        train = tuple(training(source(0, g)).items())
        for t in (2, 3):
            for variant in variants(g):
                src = source(t, g, variant)
                L = []
                for row in range(1, 16):
                    model = fit(train, row)
                    L.append(
                        np.minimum.reduce(
                            [
                                prefix_lengths(
                                    optimize(lib, src, row, e, model), len(src)
                                )
                                for e in range(3)
                            ]
                        )
                    )
                learned = L[-1]
                rest = np.minimum.reduce(L[:-1])
                raw = np.arange(len(src) + 1)
                out[f"{t}.{g}.{variant}"] = {
                    "public": thresholds(rest - learned),
                    "public_and_plain": thresholds(np.minimum(raw, rest) - learned),
                    "digest": sha256(np.stack(L).astype(">u4").tobytes()).hexdigest(),
                }
    return out


def run(times, inputs):
    result = {
        "orientation_order": [
            "forward",
            "backward",
            "interior_forward",
            "interior_backward",
            "common_sum",
        ],
        "selector_bits": [(comb(7 * 8192 - j, 8192) - 1).bit_length() for j in (0, 1)],
        "methods": ["gamma", "flag", "fitted"],
        "gain_order": ["min", "actual", "max"],
        "weighted_order": ["gamma", "flag", "reflected_flag_diagnostic", "fitted"],
        "volumes": [
            [sum(layers(m, e) for m in range(1, s)) for s in range(1, 33)]
            for e in (0, 1)
        ],
    }
    with accelerator() as lib:
        start = perf_counter()
        result["census"] = census(lib)
        times["census"] = perf_counter() - start
        start = perf_counter()
        result["recovery"] = recovery(lib)
        times["recovery"] = perf_counter() - start
    start = perf_counter()
    result["weighted"] = weighted()
    times["weighted"] = perf_counter() - start
    return result
