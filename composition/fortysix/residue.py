"""Freeze modulus four. Audit the entire third panel and the fourth edits."""

from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from .common import get
from .compiler import alternatives, plan


def run(times, inputs):
    z = get("third")
    fourth = get("compiler", inputs)["rows"]
    cases = [r[1:] for r in z["cases"]] + [
        z["cases"][i][1:] + [e] for i, e, *_ in fourth if e
    ]
    text = []
    for seed in z["seeds"]:
        p = list(range(1, 67))
        Random(seed).shuffle(p)
        text += p
    cache = {(): plan([])}

    def solve(s):
        if s not in cache:
            cache[s] = next(
                t for e, t in alternatives(solve(s[:-1])) if tuple(e) == s[-1]
            )
        return cache[s]

    for j, c in enumerate(cases):
        t = solve(tuple(map(tuple, c)))
        text += [j, len(t["outputs"])]
        for _, a, b in t["ops"]:
            text.extend([abs(a), abs(b)])
        text.extend(map(abs, t["outputs"]))
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-DTHIRD",
                "-DRELEASE_SUM=4",
                "-O3",
                "-march=native",
                Path(__file__).parents[1] / "fortyfive/pilots/ordered.cpp",
                "-o",
                path,
            ]
        )
        out = check_output([path], text=True, input=" ".join(map(str, text)))
    rows = []
    for line in out.splitlines():
        j, n, m, *parts = map(int, line.split())
        r = [parts[k : k + 4] for k in range(0, len(parts), 4)]
        if not r:
            continue
        if j < len(z["cases"]):
            assert z["records"][str(j)][-1][-1] == r[-1]
        rows.append(
            [
                j,
                r[-1],
                [max(r[i][t], r[i + 1][t]) for i in [3, 5] for t in (1, 2, 3)],
                [x[0] for x in r[3:7]],
            ]
        )
    return dict(count=len(cases), rows=rows)
