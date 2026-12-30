"""Minimum number of two-swap parents at optimum terminal price."""

from functools import cache
from itertools import combinations

from ..fiftyfive.oddmotion import mask, rows
from ..fiftyseven._defect import Dual
from ..fortyseven.common import past
from .repairs import menu, table


def invert(L):
    U = (1 << 31) - 1

    @cache
    def cover(rest, masks):
        if not rest:
            return 0
        options = min(
            ([m for m in masks if m >> j & 1] for j in range(31) if rest >> j & 1),
            key=len,
        )
        return min((1 + cover(rest & ~m, masks) for m in options), default=100)

    full = tuple(sorted(set(L.values())))
    target = cover(U, full)
    available = {p: m for p, m in L.items() if cover(U & ~m, full) == target - 1}
    links = {}
    for p, m in available.items():
        links.setdefault(p[:2], set()).add(m)
    replies = {p: 0 for p in links}
    for p, masks in links.items():
        for m in masks:
            replies[p] |= m
    _, parents, pack = menu(replies, U)
    # Omit parents whose entire terminal service is duplicated at one other
    # parent. The replacement can only reduce the parent and leaf counts.
    keep = []
    for p in sorted(links, key=lambda p: -len(links[p])):
        if not any(links[p] <= links[q] for q in keep):
            keep.append(p)
    lower = 0
    for size in range(len(parents), target + 1):
        for chosen in combinations(keep, size):
            masks = tuple(sorted(set.union(*(links[p] for p in chosen))))
            if cover(U, masks) == target:
                _, leaves, _ = menu(
                    {p: m for p, m in available.items() if p[:2] in chosen}, U
                )
                assert len(leaves) == target
                return {
                    "terminal": target,
                    "accessible": len(available),
                    "undominated": len(keep),
                    "lower_parents": parents,
                    "packing": pack,
                    "rejected": lower,
                    "minimum": size,
                    "witness": leaves,
                }
            lower += 1
    raise AssertionError


def run(times, inputs):
    S, X, _, _ = rows(8)
    R = {mask(t): tuple(map(int, v)) for t, v in zip(S, X, strict=True)}
    old = past(57, "erased")
    dual = Dual(map(tuple, old["B"]))
    result = []
    for k in (1, 3):
        L, _ = table(R, dual, old["ends"][k - 1])
        result.append(invert(L[-1]))
    return result
