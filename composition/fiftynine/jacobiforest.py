"""Simultaneous short paths at 572. Preserve every consumed consecutive sum."""

from itertools import combinations, pairwise, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyeight.movement_palette import palettes, program
from ._jacobiforest import DRIVER
from ._jacobitails import controls


def paths(d, s, m):
    endpoints = [i for i, a in enumerate(d, 1) if a == 1]
    core = [i for i, a in enumerate(d, 1) if a == 2]
    choices = []
    for a, b in combinations(endpoints, 2):
        for x in permutations(core, m - 2):
            w = (a, *x, b)
            if any(u + v not in s for u, v in pairwise(w)):
                continue
            paid = tuple(
                sum(w[i : i + l]) for l in range(2, m + 1) for i in range(m - l + 1)
            )
            if len(set(paid)) < len(paid) or set(paid[m - 1 :]).intersection(s):
                continue
            choices.append((w, paid))
    return choices


def cases(a, b):
    for j, (d, s) in enumerate(palettes(3)):
        rhs = paths(d, s, b)
        for x, y in paths(d, s, a):
            dd = tuple(0 if k in x else v for k, v in enumerate(d, 1))
            ss = tuple(v for v in s if v not in y)
            for u, v in rhs:
                if (
                    (a == b and x > u)
                    or set(v).intersection(y)
                    or set(x).intersection(u)
                ):
                    continue
                r = tuple(0 if k in u else z for k, z in enumerate(dd, 1))
                p = tuple(t for t in ss if t not in v)
                assert sum(r) == 2 * len(p) == 2 * (24 - a - b)
                assert len(set(x + u)) == a + b and len(set(y + v)) == len(y + v)
                yield j, x, u, r, p, y + v


def native(quota=65000):
    jobs = []
    for b in (3, 2, 1):
        for j, (d, s) in enumerate(palettes(b)):
            jobs.append(" ".join(map(str, (b, j, quota, *d, *s))) + "\n")
    assert len(jobs) == 1389
    with TemporaryDirectory() as t:
        exe = Path(t) / "solve"
        cpp = exe.with_suffix(".cpp")
        base = program().split("int main()")[0]
        base = base.replace(
            "static void dfs(",
            "static bool shallow; static Count truncated; static void dfs(",
        )
        cpp.write_text(
            base.replace(
                "  assert(mode && choices);",
                "  if (shallow) { ++truncated; return; }\n  assert(mode && choices);",
            )
            + DRIVER
        )
        check_output(["g++", "-std=c++17", "-O3", cpp, "-o", exe])
        raw = check_output([exe], text=True, input="".join(jobs))
    results = [
        list(map(int, line.split()))
        for line in raw.splitlines()
        if not line.startswith("w")
    ]
    assert len(results) == 30 and all(
        len(r) == 14 and r[6] == 0 and r[3] == r[4] + r[-1] + r[-2]
        for r in results[:-3]
    )
    return results


def run(times=None, inputs=None):
    rows = native()
    return {"records": rows[:-3], "prefixes": rows[-3:], "controls": controls()}
