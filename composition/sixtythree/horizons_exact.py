"""Reprice the newly exposed corners until the four-question envelope closes."""

import subprocess
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory

from ..sixtyone.horizons_flags import prune
from ._write import emit
from .horizons_flags import PROGRAM, E, arm


def run():
    data = E.old(56, "rankflag")["masses"]
    rows = E.old(62, "horizons_flags")["lines"]
    new = E.old(63, "horizons_flags")
    policies = {(x, y): [i, t] for _, _, _, _, i, x, y, t in rows}
    for i, _, recipes in new["repairs"]:
        for x, y, t in recipes:
            policies.setdefault((x, y), [i, t])
    verified = {Fraction(a, b) for a, b, v in new["tariffs"]}
    fields = []
    for A, T in E.ARMS[:3]:
        W = E.group(data, A)
        fields.append((len(W),))
        for v, w in W:
            cell = 4 * (v[T[0] - 1] - 1) + v[T[1] - 1] - 1
            fields.append((cell, w, int(not all(v)), *(j - 1 for j in v[:5])))
    history = []
    with TemporaryDirectory() as d:
        path = Path(d) / "probe"
        subprocess.run(
            ["g++", "-std=c++20", "-xc++", "-O2", "-", "-o", str(path)],
            check=True,
            input=PROGRAM,
            text=True,
        )
        for _ in range(8):
            hull = prune(policies)
            corners = {Fraction(y - v, u - x) for (x, y), (u, v) in pairwise(hull)}
            missing = sorted(corners - verified)[:6]
            if not missing:
                return {
                    "prices": [[x, y, *policies[x, y]] for x, y in hull],
                    "corners": list(map(str, sorted(corners))),
                    "history": history,
                }
            verified.update(missing)
            probes = []
            for b in missing + [missing[-1]] * (6 - len(missing)):
                low = min(x * b.numerator + y * b.denominator for x, y in hull)
                probes.append((b.numerator, b.denominator, low))
            result = subprocess.check_output(
                [str(path)],
                text=True,
                input="".join(
                    " ".join(map(str, row)) + "\n" for row in probes + fields
                ),
            )
            trials = [list(map(int, r.split())) for r in result.splitlines()]
            history.append([probes[: len(missing)], trials])
            for i, full, size, *points in trials:
                if full != 65535:
                    continue
                better = [
                    (p, q, z, h)
                    for (p, q, b), z, h in zip(
                        probes, points[::2], points[1::2], strict=True
                    )
                    if z < b
                ]
                if not better:
                    continue
                recipes = arm(data, i, {"hull": [[0, E.M, h] for p, q, z, h in better]})
                for p, q, z, h in better:
                    assert min(x * p + y * q for x, y, t in recipes) == z
                for x, y, t in recipes:
                    policies.setdefault((x, y), [i, t])
    raise AssertionError("unclosed hull")


if __name__ == "__main__":
    emit(run)
