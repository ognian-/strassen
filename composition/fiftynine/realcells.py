"""Reopen all coefficients left by the rational exclusions through five cells."""

import json
from collections import Counter

from ._realpairs import cases, ratios, solve

REQUIRES = ("cells", "five")


def run(times=None, inputs=None):
    five = json.loads((inputs / "five.json").read_text())
    lists = json.loads((inputs / "cells.json").read_text())
    all_cases = []
    count = Counter()
    for key, w, d, status in cases(five, lists):
        if status == "family":
            result = ratios(w)
            assert all(q in (["zero"], ["complex"], [[], []]) for f, q in result[1])
        else:
            result = solve(key[1], w, d)
        k, n = key[:2]
        count[k, n, "lists"] += 1
        if result[0] == "finite":
            for sol in result[1]:
                assert sol[1] in {
                    "zero",
                    "complex",
                    "copy",
                    "addresses",
                    "direct",
                    "pivot",
                }
                count[k, n, sol[1]] += 1
        else:
            count[k, n, result[0]] += 1
        all_cases.append([key, w, d, result])
    return {"totals": sorted(count.items()), "checks": all_cases}
