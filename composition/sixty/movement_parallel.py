"""Named triple omissions on the deficiency-two side of the rank boundary."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations, product
from math import comb
from pathlib import Path

from .movement_stars import bits


@cache
def occupy(jobs):
    if not jobs:
        return (0,)
    return tuple(
        sorted({u | j for u in occupy(jobs[:-1]) for j in bits(jobs[-1] & ~u)})
    )


def readout(jobs):
    n = len(jobs)
    triples = list(combinations(range(n), 3))
    colors = [
        occupy(tuple(x for j, x in enumerate(jobs) if j not in e)) for e in triples
    ]
    stars = [[] for _ in range(n)]
    for e, c in zip(triples, colors, strict=True):
        for j in e:
            stars[j].append(c)
    return [sorted(row) for row in stars], {
        e for e, c in zip(triples, colors, strict=True) if not c
    }


def group(stars):
    missing = [row.count(()) for row in stars]
    h = max(missing)
    support = {j for j, v in enumerate(missing) if v}
    if not h or all(missing[j] == comb(len(support) - 1, 2) for j in support):
        return set(combinations(sorted(support), 3)), {}
    z = missing.count(h)
    loops = (
        {j for j, v in enumerate(missing) if v == h} if h > comb(z - 1, 2) else set()
    )
    live = sorted(set(range(len(stars))) - loops)
    n = len(live)
    z = len(loops)
    classes = {}
    needed = set()
    for v in sorted({missing[j] for j in live}):
        if not v:
            continue
        p = next(w for w in range(1, n + 1) if comb(z + w - 1, 2) == v)
        visible = frozenset(j for j in live if missing[j] == v)
        assert len(visible) % p == 0
        if p == 1:
            for i in sorted(visible):
                classes[frozenset({i})] = None
        elif p == len(visible):
            classes[visible] = None
        else:
            needed.add(p)
    details = {}
    if needed:
        if loops:
            occupied = {u for j in loops for color in stars[j] for u in color}
            core = next(iter(occupied))
            for u in occupied:
                core &= u
        else:
            core = 0
            for row in stars:
                for color in row:
                    for u in color:
                        core |= u
        assert core.bit_count() == n - 2
        selected = {}
        for i in live:
            observations = Counter()
            for color in stars[i]:
                projection = tuple(
                    sorted({core & u for u in color if (core & u).bit_count() == n - 3})
                )
                if projection:
                    observations[projection] += 1
            selected[i] = observations
        seen = []
        for k in range(1, n - 1):
            for subset in combinations(bits(core), k):
                demand = sum(subset)
                if any(x & demand == x for x in seen):
                    continue
                degrees = {
                    j: sum(
                        f
                        for c, f in cnt.items()
                        if all(u & demand != demand for u in c)
                    )
                    for j, cnt in selected.items()
                }
                if not any(degrees.values()):
                    continue
                seen.append(demand)
                for p in needed:
                    for r in range(2, p + 1):
                        lo = comb(r, 2)
                        hi = (r - 1) * (n - p)
                        if Counter(degrees.values()) == Counter(
                            {lo: n - p, hi: r, 0: p - r}
                        ):
                            names = frozenset(j for j, d in degrees.items() if d != lo)
                            classes[names] = None
                            details.setdefault(
                                names, (r, demand, sorted(degrees.items()))
                            )
    bad = {e for P in classes for e in combinations(sorted(P | loops), 3)}
    return bad, {
        "loops": sorted(loops),
        "parts": [[sorted(P), details.get(P)] for P in classes],
    }


def build(p, styles, z=()):
    # Each part has p-1 private sites. Removing any one member fills them.
    # An uncut part sends its first member to one of c-2 common sites.
    k = sum(p) - len(p)
    joint = ((1 << (len(p) - 2)) - 1) << k
    jobs = []
    offset = 0
    for m, style in zip(p, styles, strict=True):
        sites = [1 << (offset + j) for j in range(m - 1)]
        for j in range(m):
            private = sum(sites[max(0, j - 1) : j + 1]) if style else sum(sites)
            jobs.append(private | (joint if j == 0 else 0))
        offset += m - 1
    k = sum(p) - 2
    jobs.extend((1 << (k + i)) | u for i, u in enumerate(z))
    return tuple(jobs)


def run():
    report = []
    examples = []
    for p, z in [
        ((2, 2), 1),
        ((2, 2), 2),
        ((3, 3), 0),
        ((3, 3), 1),
        ((2, 2, 2), 1),
        ((3, 3, 3), 0),
        ((3, 3, 2), 1),
        ((3, 3, 4), 0),
        ((4, 4), 0),
    ]:
        universe = (1 << (sum(p) - 2)) - 1
        routes = sorted(
            {
                build(p, t, zs)
                for t in product(range(2), repeat=len(p))
                for zs in product((0, universe), repeat=z)
            }
        )
        masks = Counter()
        recovered = 0
        for jobs in routes:
            stars, bad = readout(jobs)
            found, w = group(stars)
            assert found == bad
            if len(examples) == len(report):
                examples.append([jobs, w])
            if w:
                for P, item in w["parts"]:
                    if item:
                        recovered += 1
                        masks[len(P), item[0]] += 1
        report.append([p, z, len(routes), recovered, sorted(masks.items())])
    return {"populations": report, "examples": examples}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
