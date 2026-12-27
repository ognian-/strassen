"""What partial disclosure buys before installation and before a shared reading."""

from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

from ..fiftyfour._walkmenus import cover, mask, minimal, pack
from ..liv_pilot.punctures import cells, ray_reader, spatial
from ._motionbill import tariff
from ._motionmenus import compare as sat_prices
from ._motionmenus import demands, swaps
from ._motionprivate import lower


def compare(C, I, cap=12, save=False):
    p = sat_prices(C, I, cap)
    p["private"] = lower([q for *_, q, h in C], cap, p["messages"], save)
    return p


def merge(C):
    E = defaultdict(list)
    for row in C:
        E[row[0]].append(row)
    merged = []
    for e, L in E.items():
        d = tuple(minimal([x for r in L for x in r[3]]))
        h = tuple(minimal([x for r in L for x in r[4]]))
        merged.append((e, 0, [i for r in L for i in r[2]], d, h))
    return merged


def phase(R, first):
    groups = defaultdict(list)
    for i, r in enumerate(R):
        groups[r["free"], r["word"][0] if first else 0].append(i)
    largest = max(groups.values(), key=len)
    return {
        "multiplicities": sorted(Counter(map(len, groups.values())).items()),
        "collision": [R[i]["word"] for i in largest],
    }


def box(S, n):
    """Fixed bank using two projected coordinate spans."""
    m = n - 1
    xlo, xhi, ylo, yhi = S
    endpoints = list(range(-m, 1))
    stride = m // 4 + 1
    intervals = [
        (min(I), m + max(I))
        for j in range(0, m + 1, stride)
        if (I := endpoints[j : j + stride])
    ]
    if xhi - xlo >= n or yhi - ylo >= n or max(-xlo, xhi, -ylo, yhi) >= n:
        X = Y = next(p for p in intervals if p[0] <= -1 and p[1] >= 1)
    else:
        X, Y = (
            next(p for p in intervals if p[0] <= lo and p[1] >= hi)
            for lo, hi in [(xlo, xhi), (ylo, yhi)]
        )
    U = [
        j
        for j, ((x, y), _, r, _) in enumerate(cells(n), 1)
        if r <= m and 3 * X[0] < x < 3 * X[1] and 3 * Y[0] < y < 3 * Y[1]
    ]
    assert len(U) <= 3 * m * m
    return tuple(U)


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    R, I, _, _ = pack(3)
    read = ray_reader(3, [p for p, *_ in cells(3)])
    W = [read(spatial(r["word"])) for r in R]
    result["phase"] = [phase(R, first) for first in [False, True]]
    result["triangle_components"] = [swaps(0, b) for b in (0, 1)]
    times["data"] = perf_counter() - stamp
    for public, free in product((False, True), repeat=2):
        name = ("first_" if public else "") + ("free" if free else "based")
        stamp = perf_counter()
        C = demands(R, W, public, free)
        base = compare(C, I, save=not public)
        base["classes"] = len(C)
        base["fully_disclosed"] = sorted(
            Counter(len(cover(q)) for *_, q, h in C).items()
        )
        base["no_summary"] = cover({x for *_, q, h in C for x in q})
        if public:
            base["edge_specific"] = {
                str(v): compare([r for r in C if r[1] == v], I) for v in (1, 3, 6)
            }
            for v in (1, 3, 6):
                D = [r for r in C if r[1] == v]
                panel = cover({x for *_, q, h in D for x in q})
                assert len(panel) == 16
                base["edge_specific"][str(v)].update(
                    unconditional=panel, half=compare(D, I, len(panel) // 2)
                )
            base["decoder_only"] = compare(merge(C), I)
        else:
            base["tariff"] = tariff(C, base["menus"], W, free, R)
            assert len(base["no_summary"]) == 24
            boxes = set()
            for e, _, _, q, h in C:
                X, Y = zip(*(a for a, _ in e), strict=True)
                U = box((min(X), max(X), min(Y), max(Y)), 3)
                assert all(x & mask(U) for x in q)
                boxes.add(U)
            base["coarse_menus"] = len(boxes)
        result[name] = base
        times[name] = perf_counter() - stamp
    return result
