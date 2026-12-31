"""Anonymous incident color lists count and reconstruct omission graphs."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import factorial
from pathlib import Path


def bits(m):
    while m:
        yield m & -m
        m &= m - 1


def automorphism(stars):
    palette = {k for row in stars for k in row if k}
    if len(palette) > 1:
        out = 1
        for size in Counter(stars).values():
            out *= factorial(size)
        return out
    degrees = Counter(len(row) - row.count(0) for row in stars)
    isolated = degrees.pop(0, 0)
    out = factorial(isolated)
    for d, v in degrees.items():
        size = len(stars) - isolated - d
        assert size > 0 and v % size == 0
        out *= factorial(size) ** (v // size) * factorial(v // size)
    return out


def census(n, t, interval):
    # A bit at index S records the set S of occupied sites, equivalently
    # the complement of the named holes. Site names never move.
    sites = range(1 << n)
    slots = (
        sorted({(1 << j) - (1 << i) for i in range(n) for j in range(i + 1, n + 1)})
        if interval
        else list(sites)[1:]
    )
    edges = list(combinations(range(t), 2))
    inc = [[i for i, e in enumerate(edges) if v in e] for v in range(t)]
    subsets = [s for s in sites if 0 < s.bit_count() <= t - 2]

    @cache
    def tuples(jobs):
        if not jobs:
            return 1
        previous = tuples(jobs[:-1])
        out = 0
        for bit in bits(previous):
            a = bit.bit_length() - 1
            for z in bits(jobs[-1] & ~a):
                out |= 1 << (a | z)
        return out

    @cache
    def down(c):
        k = 0
        h = 0
        if c:
            k = 1
            for b in bits(c):
                s = b.bit_length() - 1
                while s:
                    k |= 1 << s
                    s = (s - 1) & (b.bit_length() - 1)
            for s in subsets:
                if all(k >> (s ^ b) & 1 for b in bits(s)):
                    h |= 1 << s
        # omit S=0. For every other S, bits give actual survival
        # and deletion at that subset's induction step.
        return k & ~1, h & ~k

    def induction(colors):
        live = [0] * t
        lost = [0] * t
        rows = [down(c) for c in colors]
        for (i, j), (a, b) in zip(edges, rows, strict=True):
            live[i] |= a
            live[j] |= a
            lost[i] |= b
            lost[j] |= b
        no_live = no_lost = 0
        for (i, j), (a, b) in zip(edges, rows, strict=True):
            no_live |= b & live[i] & live[j]
            no_lost |= a & lost[i] & lost[j]
        assert not no_live & no_lost
        return no_live.bit_count(), no_lost.bit_count()

    profiles = {}
    counts = Counter()
    regimes = [Counter() for _ in range(4)]
    for jobs in combinations_with_replacement(slots, t):
        colors = [tuples(jobs[:i] + jobs[i + 1 : j] + jobs[j + 1 :]) for i, j in edges]
        stars = tuple(sorted(tuple(sorted(colors[j] for j in J)) for J in inc))
        if tuples(jobs):
            rank = 0
        elif any(tuples(jobs[:i] + jobs[i + 1 :]) for i in range(t)):
            rank = 1
        elif any(colors):
            rank = 2
        else:
            rank = 3
        assert rank < 2 or len(set(colors) - {0}) <= 1
        R = regimes[rank]
        R["jobs"] += 1
        if rank <= 1:
            # At the first step, all absent edges are induced by
            # their support for a full or one-deficient job system.
            broken = set()
            for e, c in zip(edges, colors, strict=True):
                if not c:
                    broken.update(e)
            assert all(
                bool(c) == (i not in broken or j not in broken)
                for (i, j), c in zip(edges, colors, strict=True)
            )
        a, b = induction(colors)
        R["only_lost"] += a
        R["only_live"] += b
        if stars not in profiles:
            mult = automorphism(stars)
            profiles[stars] = mult
            counts[mult] += 1
    return {
        "n": n,
        "t": t,
        "interval": interval,
        "by_deficiency": regimes,
        "stars": len(profiles),
        "automorphisms": sorted(counts.items()),
        "named": sum(v * (factorial(t) // k) for k, v in counts.items()),
    }


def run():
    board = census(6, 5, True)
    assert (board["stars"], board["named"]) == (40229, 3300371)
    return [board, census(4, 4, False)]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    Path(p.parse_args().out).write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
