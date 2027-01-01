"""Read the actual signed intersections, with fixed purchases or interventions."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from .scroll_surface import HERE


def table():
    d = json.loads((HERE / "scroll_normal.json").read_text())
    g = d["families"][0]["gram"]
    h = d["cross"]

    def hit(a, b):
        x, y = a % 66, b % 66
        z = g[(x - y) % 33] if x // 33 == y // 33 else h[(min(x, y) - max(x, y)) % 33]
        return z if a // 66 == b // 66 else -z

    return [[hit(i, j) for j in range(66)] for i in range(132)]


def bits(x):
    while x:
        m = x & (-x)
        yield m.bit_length() - 1
        x ^= m


def price(rows, N, sign_only=False):
    pairs = (
        ((i, i + 66) for i in range(66))
        if sign_only
        else combinations(range(len(rows)), 2)
    )
    sets = set()
    for i, j in pairs:
        m = sum(1 << k for k in range(N) if rows[i][k] != rows[j][k])
        sets.add(m)
    assert 0 not in sets
    sets = sorted(sets, key=lambda x: (x.bit_count(), x))
    # Fix one purchase at zero by translation and, if necessary, sign-family reversal.
    after = [x for x in sets if not x & 1]
    cover = [sum(1 << j for j, x in enumerate(after) if x >> k & 1) for k in range(N)]
    calls = 0

    def solve(todo, avail, budget):
        nonlocal calls
        calls += 1
        if not todo:
            return []
        if not budget:
            return None
        cand = after[(todo & -todo).bit_length() - 1] & avail
        if budget == 1:
            while cand and todo:
                bit = todo & -todo
                cand &= after[bit.bit_length() - 1]
                todo ^= bit
            return [(cand & -cand).bit_length() - 1] if cand else None
        for k in bits(cand):
            avail ^= 1 << k
            r = solve(todo & ~cover[k], avail, budget - 1)
            if r is not None:
                return [k, *r]
        return None

    tests = []
    for d in range(1, N + 1):
        calls = 0
        r = solve((1 << len(after)) - 1, (1 << N) - 2, d - 1)
        tests.append(calls)
        if r is not None:
            reg = [0, *r]
            m = sum(1 << k for k in reg)
            assert all(x & m for x in sets)
            break
    return {
        "schedule": reg,
        "calls": tests,
        "obligations": len(sets),
        "distance": sets[0].bit_count(),
    }


def deadlines(rows, sign_only=False):
    pairs = (
        ((i, i + 66) for i in range(66))
        if sign_only
        else combinations(range(len(rows)), 2)
    )
    result = [0] * 33
    for i, j in pairs:
        D = [k for k in range(33) if rows[i][k] != rows[j][k]]
        result = result[: len(D)]
        for t in range(len(result)):
            result[t] = max(result[t], D[t] + 1)
    return result


def adaptive(rows, N, lower):
    colors = sorted({x for row in rows for x in row})
    part = [
        [sum((a[k] == x) << i for i, a in enumerate(rows)) for x in colors]
        for k in range(N)
    ]
    full = (1 << len(rows)) - 1

    @cache
    def solve(s, d):
        n = s.bit_count()
        if n == 1:
            return -(s.bit_length())
        if n > len(colors) ** d:
            return None
        candidates = []
        for i in range(1 if s == full else N):
            buckets = sorted(
                (s & x for x in part[i] if s & x), key=lambda x: -x.bit_count()
            )
            if buckets[0].bit_count() > len(colors) ** (d - 1) or len(buckets) == 1:
                continue
            candidates.append((buckets[0].bit_count(), i, buckets))
        for _, k, buckets in sorted(candidates):
            if all(solve(x, d - 1) is not None for x in buckets):
                return k
        return None

    def build(s, d):
        v = solve(s, d)
        if v < 0:
            return -1 - v
        return [
            v,
            {
                x: build(s & m, d - 1)
                for x, m in zip(colors, part[v], strict=True)
                if s & m
            },
        ]

    tests = []
    for d in range(lower, 16):
        trial = solve(full, d)
        tests.append([d, solve.cache_info().currsize])
        if trial is not None:
            tree = build(full, d)
            for i, a in enumerate(rows):
                ans = tree
                while isinstance(ans, list):
                    ans = ans[1][a[ans[0]]]
                assert i == ans
            return {"tree": tree, "depth": d, "steps": tests}
    raise AssertionError


def run():
    T = table()
    Z = [[int(x != 0) for x in row] for row in T[:66]]
    result = {}
    for title, rows, only in (
        ("polar", T, True),
        ("signed", T, False),
        ("zeros", Z, False),
    ):
        result[title] = {"prefix": deadlines(rows, only)}
        for N in (33, 66):
            classes = list(dict.fromkeys(tuple(x[:N]) for x in rows))
            assert (
                len(classes) == (44 if N == 33 else 66)
                if title == "zeros"
                else len(classes) == 132
            )
            result[title][N] = q = price(classes, N, only)
            q["classes"] = len(classes)
            if N == 33:
                q["prefix"] = deadlines(classes, only)
            if not only:
                lower = (
                    len(result["polar"][N]["schedule"])
                    if title == "signed"
                    else (len(classes) - 1).bit_length()
                )
                q["adaptive"] = adaptive(classes, N, lower)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
