"""Origins, right-censoring and optimal independent integer cutoffs."""

from collections import Counter
from math import comb, prod
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._chronos import (
    OBJECTIVES,
    WIDTHS,
    D,
    H,
    N,
    block,
    observations,
    pilot,
    word_split,
    work,
)


def caps(code, limits):
    r = []
    for x in limits:
        code, v = divmod(code, x + 1)
        r.append(v)
    assert code == 0
    return r


def literal(DNA, limits, x, h):
    rep = {}
    for i, r in enumerate(x):
        key = tuple(map(min, r, limits))
        j = rep.setdefault(key, i)
        assert DNA[i : i + h] == DNA[j : j + h]
    return len(rep)


def horizon(exe, off):
    x, r, w, a = block(off)
    R = r[:N]
    limits = list(map(max, zip(*R)))
    source = "\n".join(" ".join(map(str, row)) for row in [*R, *zip(w, a)])
    raw = iter(check_output([exe], text=True, input=source).splitlines())
    volume = int(next(raw))
    assert prod(v + 1 for v in limits) == volume
    replies = observations(w, a)
    data = {}
    for name in OBJECTIVES:
        z = replies[name]
        last, i, j, censored, *diff = map(int, next(raw).split())
        hist = dict(zip(diff[::2], diff[1::2]))
        assert censored + sum(hist.values()) == comb(N, 2)
        assert last == word_split(z, i, j) == max(hist)
        thresholds = {}
        changes = []
        old = None
        for h in range(1, H + 1):
            t = list(map(int, next(raw).split()))
            assert len(t) == 6
            bit, count, first, slots, n, idx = t
            if (bit, slots) != old:
                changes.append([h, bit, slots])
            old = bit, slots
            if h not in WIDTHS and h != 92:
                continue
            u, v = caps(first, limits), caps(idx, limits)
            assert bit == sum(q.bit_length() for q in u)
            assert slots == prod(q + 1 for q in v)
            classes = Counter(z[i : i + h] for i in range(N))
            assert sum(comb(q, 2) for q in classes.values()) == comb(N, 2) - sum(
                m for d, m in hist.items() if d <= h
            )
            common = pilot.minimum(R, [z[i : i + h] for i in range(N)])
            c13 = pilot.first_conflict(
                (pilot.clip(u, 13) for u in R), [z[i : i + h] for i in range(N)]
            )
            thresholds[h] = {
                "count": len(classes),
                "singletons": sum(q == 1 for q in classes.values()),
                "common": common,
                "cap13": c13,
                "key": [bit, count, u, literal(z, u, R, h)],
                "packed": [slots, n, v, literal(z, v, R, h)],
            }
        data[name] = {
            "last": [last, i, j],
            "censored": censored,
            "censored_lengths": [H, D - 1],
            "first_split_through_128": {d: q for d, q in hist.items() if d <= H},
            "complete_pairs_beyond_128": sum(q for d, q in hist.items() if d > H),
            "sufficient": thresholds,
            "changes": changes,
        }
    assert next(raw, None) is None
    clock = work(r, w)
    assert data["rule"]["last"][0] <= H and not data["rule"]["censored"]
    return {
        "start": off,
        "starts": N,
        "volume": volume,
        "bounds": limits,
        "clock": [v[-1] for v in clock.values()],
        "peak_bits": max(x).bit_length(),
        "events": [[d + 1, y] for d, y in enumerate(a) if y],
        "objectives": data,
        "complete_windows": [pilot.windows(r, w, a, h) for h in WIDTHS],
        "priority_825": pilot.enabled(r[2]) if off == 0 else None,
    }


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = Path(d) / "cap"
        check_output(
            ["g++", "-std=c++20", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        return [horizon(exe, off) for off in (0, D)]
