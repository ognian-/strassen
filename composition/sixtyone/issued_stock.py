"""Physical subsets of the old one-bit decision retained through a possible rewrite."""

import argparse
import json
from itertools import combinations, combinations_with_replacement
from pathlib import Path

from composition.sixty.rewriting import DIR, opt, unite, winners


def blocks(masks, old, tag):
    """Cover a required group by at most four labels, stock from one old mask."""
    labels = [i for i, x in enumerate(masks) if x & tag]
    out = {}
    for n in range(1, 5):
        for book in combinations(labels, n):
            union = bonus = 0
            shared = old
            for m in book:
                union |= masks[m]
                shared &= m
                if m.bit_count() == 4:
                    bonus |= masks[m]
            if tag & ~union:
                continue
            val = (
                6 * tag.bit_count()
                - (bonus & tag).bit_count()
                - (unite(masks[m] for m in book if m != 63) & tag).bit_count()
            )
            out[book] = (val, shared)
    return out


def subsets(B):
    return [s for n in range(1, len(B) + 1) for s in combinations(B, n)]


def lates(masks, tags, allsets):
    """Total price for an editable final two-bit book as a function of its admissible earlier stocks."""
    best = {}
    possible = [m for m, x in enumerate(masks[:63]) if x]
    for extra in combinations(possible, 3):
        slots = (*extra, 63)
        subs = subsets(slots)
        left, right = ([s for s in subs if s in z] for z in allsets)
        for A in left:
            x, a = allsets[0][A]
            for B in right:
                y, b = allsets[1][B]
                key = a.bit_count(), b.bit_count()
                if key not in best or x + y < best[key][0]:
                    best[key] = (x + y, {(A, B)})
                elif x + y == best[key][0]:
                    best[key][1].add((A, B))

    def write(A, B):
        choices = sorted(set(A + B))
        eligible = [
            {
                m: allowed & tag
                for m, allowed in zip(book, opt(masks, book), strict=True)
            }
            for tag, book in zip(tags, (A, B), strict=True)
        ]
        if len(choices) <= 2:
            return 0, (A, B)
        sides = list(combinations_with_replacement(choices, 2))
        cost = [
            {s: (tag & ~(v.get(s[0], 0) | v.get(s[1], 0))).bit_count() for s in sides}
            for tag, v in zip(tags, eligible, strict=True)
        ]
        return min(
            (cost[0][x] + cost[1][y], (x, y))
            for x in sides
            for y in sides
            if set(x + y) == set(choices)
        )

    summary = {}
    for key, (price, books) in best.items():
        w, t, s = min((*write(*p), p) for p in books)
        summary[key] = price, w, t, s
    return summary


def installed(allsets, menus, r):
    a, b = (out[book][1] for out, book in zip(allsets, menus, strict=True))
    options = [
        [s for s in range(64) if not s & ~x and s.bit_count() == t]
        for x, t in zip((a, b), r, strict=True)
    ]
    return min((i == j, i, j) for i in options[0] for j in options[1])[1:]


def solve(masks):
    price, [(f, g)] = winners(masks, 2)
    tags = opt(masks, (f, g))
    group = [blocks(masks, m, t) for m, t in zip((f, g), tags, strict=True)]
    both = lates(masks, tags, group)

    def branch(i, r, cap):
        return min(
            (cost, k)
            for k, (cost, m) in group[i].items()
            if len(k) <= cap and m.bit_count() >= r
        )

    independent = {
        (i, r, cap): branch(i, r, cap)
        for i in range(2)
        for r in range(7 - i)
        for cap in (2, 3, 4)
    }

    def issue(r, s):
        prefix = [(k, v) for k, v in both.items() if k[0] >= r and k[1] >= s]
        cost, w, code, m = min(v for _, v in prefix)
        options = {}
        for cap in (2, 3, 4):
            (x, A), (y, B) = independent[0, r, cap], independent[1, s, cap]
            C = (A, B)
            p = installed(group, C, (r, s))
            if cap == 4 and p[0] == p[1] and x + y < cost:
                # Any distinct physical subsets attaining the same benefit?
                swaps = []
                for i, (t, bill) in enumerate(((r, x), (s, y))):
                    swaps.append(
                        sorted(
                            {
                                v
                                for c, z in group[i].values()
                                if c == bill
                                for v in range(64)
                                if not v & ~z and v.bit_count() == t
                            }
                        )
                    )
                assert not any(i != j for i in swaps[0] for j in swaps[1])
            options[cap] = [x + y, C, p]
        return {
            "advance": r * tags[0].bit_count() + s * tags[1].bit_count(),
            "editable": [cost, w, code, m, installed(group, m, (r, s))],
            "remembered": options,
        }

    late, books = winners(masks, 4)

    def cancel(B, i, r):
        allow = opt(masks, B)

        def price(P):
            damage = [
                min(
                    (P & ~m).bit_count()
                    for m, a in zip(B, allow, strict=True)
                    if a >> j & 1
                )
                for j in range(72)
                if tags[i] >> j & 1
            ]
            return sum(damage), max(damage), P

        return min(
            price(p) for p in range(64) if p.bit_count() == r and not p & ~(f, g)[i]
        )

    drops = {
        (B, i, r): cancel(B, i, r)
        for B in books
        for i in range(2)
        for r in range(7 - i)
    }
    out = {}
    for r in range(7):
        for s in range(6):
            row = issue(r, s)
            row["discard"] = min(
                (
                    drops[B, 0, r][0] + drops[B, 1, s][0],
                    B,
                    drops[B, 0, r],
                    drops[B, 1, s],
                )
                for B in books
            )
            out[f"{r},{s}"] = row
    return {"early": price, "flags": [f, g], "late": late, "boundaries": out}


def run():
    data = json.loads((DIR / "upgrade.json").read_text())
    return {
        name: solve(panel["reserve"]["served_masks"]) for name, panel in data.items()
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
