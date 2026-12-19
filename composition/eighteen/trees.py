"""Measure ambiguity for two ordered outputs on held-out 16-leaf shapes."""

from collections import Counter
from itertools import combinations
from functools import lru_cache
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from subprocess import check_output
from ..seven.trees import shapes, label, p
from ..nine.matrix import build


def cases():
    rng = Random(1816)
    lib = shapes(16)
    for h in rng.sample(range(len(lib)), 16):
        for x in rng.sample(range(1, 32768), 2):
            yield h, x, p.clades(label(lib[h]))[:-1]


@lru_cache(None)
def depth(qs):
    if len(qs) < 2:
        return 0
    return 1 + min(
        max(depth(a), depth(b))
        for j in range(15)
        if (a := tuple(x for x in qs if x >> j & 1))
        and (b := tuple(x for x in qs if not x >> j & 1))
    )


def fixed(diffs):
    for n in range(16):
        for sel in combinations(range(15), n):
            m = sum(1 << j for j in sel)
            if all(x & m for x in diffs):
                return sel


def intrinsic(groups, panel):
    # All pairwise sign comparisons through a fixed tree distance.
    # Components need only a spanning forest for transmission.
    by = {h: masks for h, x, masks in panel}
    report = []
    for d in range(2, 17):
        codes = {}
        for h, masks in by.items():
            parent = list(range(16))

            def root(i):
                while parent[i] != i:
                    i = parent[i]
                return i

            forest = []
            for i, j in combinations(range(16), 2):
                edge = (1 << i) | (1 << j)
                if root(i) != root(j) and sum((m & edge).bit_count() == 1 for m in masks) <= d:
                    parent[root(i)] = root(j)
                    forest.append(edge)
            codes[h] = forest
        misses = [0, 0]
        train = {h for h, x, m in panel[:8]}
        for r in groups:
            h = r["shape"]
            for x, y in combinations(r["targets"], 2):
                if not any(((x ^ y) & p).bit_count() == 1 for p in codes[h]):
                    misses[int(h not in train)] += 1
        report.append(
            [
                d,
                max(map(len, codes.values())),
                sum(len(v) for h, v in codes.items() if h not in train),
                *misses,
            ]
        )
        if not any(misses):
            break
    return report


def run(times, inputs):
    panel = list(cases())
    data = "".join(" ".join(map(str, [h, x, *m])) + "\n" for h, x, m in panel)
    with TemporaryDirectory() as d:
        raw = check_output([build(d, "trees", Path(__file__).parent)], input=data, text=True)
    stats = []
    groups = []
    for line in raw.splitlines():
        h, x, z, hops, n, *rest = map(int, line.split())
        if z == -1:
            stats.append([h, x, hops, n, *rest])
            continue
        qs = tuple(rest[: 2 * n : 2])
        scores = rest[1 : 2 * n : 2]
        common = rest[2 * n :]
        groups.append(
            dict(
                shape=h,
                first=x,
                distance=z,
                hops=hops,
                targets=qs,
                prices=scores,
                common=common,
                depth=depth(qs),
            )
        )

    def tally(rows, mask):
        counts = Counter()
        diffs = set()
        for r in rows:
            counts["groups"] += 1
            counts["depth" + str(r["depth"])] += 1
            for j, i in combinations(range(len(r["targets"])), 2):
                shared = r["common"][i * (i - 1) // 2 + j]
                x = r["targets"][i] ^ r["targets"][j]
                diffs.add(x)
                counts["pairs"] += 1
                counts["unequal"] += r["prices"][i] != r["prices"][j]
                counts["common"] += shared
                counts["misses"] += not x & mask
                counts["conflicts"] += not x & mask and not shared
        return dict(counts=counts, fixed=fixed(sorted(diffs)), differences=len(diffs))

    train = [r for r in groups if r["shape"] in {h for h, x, m in panel[:8]}]
    sel = tally(train, 32767)["fixed"]
    return dict(
        stats=stats,
        intrinsic=intrinsic(groups, panel),
        train=tally(train, sum(1 << i for i in sel)),
        test=tally(groups[len(train) :], sum(1 << i for i in sel)),
        groups=groups,
    )
