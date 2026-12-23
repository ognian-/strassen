"""Freeze the low bit and two-bit sum on all fifth edits from the joint winners."""

from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortysix.compiler import alternatives
from .common import past
from .compiler import parents


def run(times, inputs):
    cases = []
    seen = set()
    for e, t in parents():
        if not e:
            continue
        for f, u in alternatives(t):
            key = tuple(map(tuple, u["ops"]))
            if not f or key in seen:
                continue
            seen.add(key)
            cases.append([e, f, u])
    text = []
    for seed in past(45, "third")["seeds"]:
        p = list(range(1, 67))
        Random(seed).shuffle(p)
        text += p
    for j, (_, _, t) in enumerate(cases):
        text += [j, len(t["outputs"])]
        for _, a, b in t["ops"]:
            text.extend([abs(a), abs(b)])
        text.extend(map(abs, t["outputs"]))
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        for mod, flag in ((2, 0), (4, 0), (2, 21)):
            check_call(
                [
                    "g++",
                    "-std=c++20",
                    "-DTHIRD",
                    f"-DRELEASE_SUM={mod}",
                    *([f"-DRELEASE_FLAG={flag}"] if flag else []),
                    "-O3",
                    "-march=native",
                    Path(__file__).parents[1] / "fortyfive/pilots/ordered.cpp",
                    "-o",
                    path,
                ]
            )
            data = check_output([path], text=True, input=" ".join(map(str, text)))
            rows = []
            for line in data.splitlines():
                j, n, m, *parts = map(int, line.split())
                r = [parts[k : k + 4] for k in range(0, len(parts), 4)]
                if not r:
                    continue
                rows.append(
                    [
                        j,
                        r[-1],
                        [max(r[i][t], r[i + 1][t]) for i in [3, 5] for t in (1, 2, 3)],
                        [x[0] for x in r[3:7]],
                    ]
                )
            out.append(rows)
    return dict(edits=[q[:2] for q in cases], floors=out)
