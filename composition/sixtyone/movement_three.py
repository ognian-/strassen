"""Public stopping and disclosure before a third paid swap."""

import json
from argparse import ArgumentParser
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path

from ..sixty.movement_advice import read, setup


def maximum(rows):
    keep = []
    for x in sorted(set(rows), key=lambda x: (-x.bit_count(), x)):
        if x and all(x & ~k for k in keep):
            keep.append(x)
    return keep


def cover(rows, whole):
    @cache
    def best(U):
        if not U:
            return []
        x = min(
            (i for i in range(105) if U >> i & 1),
            key=lambda i: sum((z >> i) & 1 for z in rows),
        )
        return min(([m] + best(U & ~m) for m in rows if (m >> x) & 1), key=len)

    return best(whole)


def legal(U, probes, fault):
    if len(fault) == 1:
        return gcd(*(w[fault[0]] for w in probes)) == 1
    i, j = fault
    return gcd(*(x[i] * y[j] - x[j] * y[i] for x, y in combinations(probes, 2))) == 2


def options(S, U, root, cases, lengths):
    def walk(h, t, r=(), p=()):
        if not t:
            yield r, p
            return
        for j, q, g, z in S.children(*h):
            probe = z.values
            sig = r + (probe,) if any(probe[i] for i in U) else r
            yield from walk((q, g), t - 1, sig, (*p, j))

    words = {}
    for d in sorted(set(lengths)):
        seen = {}
        for r, p in walk((tuple(root["order"]), root["height"]), d):
            if len(r) >= min(d - 1, 2):
                seen.setdefault(r, {}).setdefault(p[:3], p)
        for i, t in enumerate(lengths):
            if t != d:
                continue
            opts = {}
            for r, z in seen.items():
                if legal(U, r, cases[i]):
                    opts.update(z)
            words[i] = opts
            assert opts
    S.children.cache_clear()
    return words


def allowed(B, start=()):
    menu = {u for choices in B.values() for u in choices}
    avail = {}
    for p in sorted(menu):
        if p[: len(start)] != start:
            continue
        z = sum(1 << i for i, opts in B.items() if p in opts or p[:2] in opts)
        avail.setdefault(z, p)
    return {m: avail[m] for m in maximum(avail)}


def packing(rows, whole):
    group = {i: 0 for i in range(105) if (whole >> i) & 1}
    for i in group:
        for m in rows:
            if (m >> i) & 1:
                group[i] |= m

    @cache
    def best(U):
        if not U:
            return []
        i = min(
            (i for i in group if U >> i & 1), key=lambda j: (group[j] & U).bit_count()
        )
        if group[i] & U == 1 << i:
            return [i] + best(U & ~group[i])
        return max([i] + best(U & ~group[i]), best(U ^ (1 << i)), key=len)

    return best(whole)


def combine(valid, whole):
    robust = [whole]
    for v in valid:
        robust = maximum(a & b for a in robust for b in v)
    return robust


def split(sides, whole):
    def side(n):
        for k in range(1, len(n) + 1):
            values = {}
            for t in combinations(n, k):
                hit = 0
                for m in t:
                    hit |= m
                values.setdefault(hit, t)
            yield {h: values[h] for h in maximum(values)}

    candidates = []
    left, right = [list(side(part)) for part in sides]
    for i, a in enumerate(left, 1):
        for j, b in enumerate(right, 1):
            for x, t in a.items():
                choice = next((v for y, v in b.items() if x | y == whole), None)
                if choice:
                    candidates.append((max(i, j), i + j, t, choice))
                    break
    return min(candidates)[2:]


def run():
    x = read("movement_advice", 60)
    S, U = setup()
    whole = (1 << 105) - 1
    rows = []
    cases = x["cases"]
    ans = []
    for r, m in zip(read("erased", 57)["ends"], x["orders"], strict=True):
        B = options(S, U, r, cases, list(map(len, m["paths"])))
        valid = allowed(B)
        sides = [allowed(B, tuple(t)) for t in m["ordered"]]
        rows.append([B, valid, sides])
        ans.append(
            {
                "open": cover(valid, whole),
                "available": [[p, m] for m, p in valid.items()],
                "fixed": [[[p, m] for m, p in group.items()] for group in sides],
                "disjoint": packing(valid, whole),
                "retain": split(sides, whole),
            }
        )
    robust = combine([v for _, v, _ in rows], whole)
    sides = [combine([v[i] for _, _, v in rows], whole) for i in range(2)]
    choices = cover(robust, whole)
    splitChoices = split(sides, whole)
    fixed = [
        sum(1 << j for j, i in enumerate(x["bits"]) if max(i, 0) == k) for k in (0, 1)
    ]
    for rec, (B, valid, both) in zip(ans, rows, strict=True):

        def path(mask, actions):
            return next(p for h, p in actions.items() if not mask & ~h)

        starts = [path(m, valid) for m in choices]
        rec["starts"] = starts
        rec["keep"] = (
            [
                [path(m, menus) for m in ms]
                for ms, menus in zip(splitChoices, both, strict=True)
            ]
            if splitChoices
            else None
        )
        rec["paths"] = []
        for j in range(len(cases)):
            t = next(i for i, m in enumerate(choices) if m >> j & 1)
            w = starts[t]
            rec["paths"].append(B[j][w] if w in B[j] else B[j][w[:2]])
    return {
        "cases": cases,
        "masks": robust,
        "menu": choices,
        "previous": [cover(v, f) for v, f in zip(sides, fixed, strict=True)],
        "disjoint": packing(robust, whole),
        "retain": splitChoices,
        "sides": sides,
        "rows": ans,
        "opposite": x["collisions"][0],
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(
        json.dumps(run(), separators=(",", ":"), sort_keys=True) + "\n"
    )
