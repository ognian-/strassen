"""Literal, priced and support-resolved unfiltered centroid charts."""

from collections import Counter
from pathlib import Path
from statistics import median
from subprocess import run as invoke
from tempfile import TemporaryDirectory

from . import _trees as tr


def audit(w, counts, number):
    """Signed intersection transform of every physical violation set."""
    arr = [counts.get(i, 0) for i in range(1 << w)]
    for h in range(w):
        for i in range(1 << w):
            if not (i >> h) & 1:
                arr[i] += arr[i | (1 << h)]
    assert arr[0] == number
    ies = Counter()
    for i, k in enumerate(arr):
        ies[i.bit_count()] += k
    assert sum((-1) ** i * v for i, v in ies.items()) == counts.get(0, 0)
    # First family of site floors with no common witness.
    ok = [(-1) ** i.bit_count() * v for i, v in enumerate(arr)]
    for h in range(w):
        for i in range(1 << w):
            if i >> h & 1:
                ok[i] += ok[i ^ (1 << h)]
    blockers = [
        i
        for i, k in enumerate(ok)
        if k == 0 and all(ok[i ^ (1 << j)] for j in range(w) if i >> j & 1)
    ]
    return {
        "signed": [(-1) ** i * ies[i] for i in range(w + 1)],
        "blockers": blockers,
        "by_mask": sorted(counts.items()),
    }


def charges(v):
    f = v["first"]
    s = v["setup"]
    j = v["visits"]
    reads = v["partitions"] * 3
    d = {
        "largest": f + v["last"],
        "narrow": v["narrow"],
        "least": v["least"],
        "heavy": v["heavy"] + reads,
        "sample": v["sampled"] + reads + v.get("samples", 0),
        "projected_inside": f + s + 2 * j + v["local_quote"],
        "fixed": f + j + v["cache_quote"],
        "projected": f + s + 2 * j + v["response_quote"],
    }
    d["fixed_writes"] = d["fixed"] + v["cache_misses"] + v["literal_writes"]
    d["projected_writes"] = d["projected"] + v["response_misses"] + v["tie_writes"]
    # Repeated identical jobs keep their recipient and lookup table,
    # no precomputation on a new C and no resale across different inputs.
    d["warm_fixed"] = f + j
    d["warm_projected"] = f + 2 * j
    return d


def process(s, row, times):
    key, words, start = row
    n = len(words) - 1
    w = len(words[0])
    buf = f"{n + 1} {w} " + " ".join(words) + "\n"
    child = invoke([s], input=buf, text=True, capture_output=True, check=True)
    stats = {}
    winners = []
    floors = {}
    for line in child.stdout.splitlines():
        k, *rest = line.split()
        a = list(map(int, rest))
        if k == "tree":
            winners.append(a)
        elif k == "floor":
            floors[a[0]] = a[1]
        elif k in {"worst", "normalized", "alias"}:
            stats[k] = a
        else:
            assert len(a) == 1
            stats[k] = a[0]
    assert len(winners) == stats["names"] and stats["volume"] == tr.volume(n)
    verify = tr.census(words, winners, stats["price"])
    lower = sum(len(set(col)) > 1 for col in zip(*words, strict=True))
    assert lower <= stats["price"]
    assert floors.get(0, 0) == (len(winners) if stats["price"] == lower else 0)
    if stats["alias"]:
        _, p, q, y, b, price, _, high = stats["alias"]
        z = y >> w | (y % (1 << w)) << w
        assert price == b + (q & z).bit_count() < b + (p & z).bit_count() == high
    clocks = list(map(float, child.stderr.split()))
    assert clocks[-1] < 2**20
    a = [clocks[i * 3 + j] for i in range(3) for j in range(3)]
    times[key] = {
        "cpu": [median(a[j * 3 + (k - j) % 3] for j in range(3)) for k in range(3)],
        "raw": a,
        "branches": clocks[9],
        "literal": clocks[10],
        "audit": clocks[11],
        "emit": clocks[12],
        "rss_kib": int(clocks[-1]),
    }
    return {
        "key": key,
        "words": words,
        "start": start,
        "lower": lower,
        "stats": stats,
        "support": verify,
        "fees": charges(stats),
        "floors": audit(w, floors, stats["volume"]),
    }


def run(times, inputs):
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "centroid"
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                "-Werror",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ],
            check=True,
        )
        return [process(exe, row, times) for row in tr.fixtures()]
