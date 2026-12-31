"""Follow rationally forced weights beyond the six-cell census."""

import json
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import voidcells as old
from ..fortyseven.common import past

REQUIRES = ("pentagon",)


def traces(td):
    source = Path(old.__file__).with_name("_singular.cpp").read_text()
    assert source.count("w <= 3 && n + m == 8") == 1
    (td / "_all.cpp").write_text(source.replace("w <= 3 && n + m == 8", "n + m == 8"))
    exe = old.compile_solver(td, "_all", td)
    data = check_output([exe], input="5 3\n4 4\n", text=True)
    oldlist = past(57, "voidcells")
    table = []
    for line in data.splitlines():
        tags = line.split()
        if tags[0] == "trace":
            table.append(tuple(map(int, tags[1:])))
        elif tags[0] == "profile":
            n, m, _reps, count = map(int, tags[1:])
            assert n + m == 8 and count == old.matchings(n)
        else:
            k, *v = map(int, tags)
            assert v[:4] == oldlist[6 - n]["stages"][k][1]
    return data, table


def directions(w):
    return [k // 16 ^ (k % 16) for k in w]


def check_dense(n, w):
    d = directions(w)
    r = max(Counter(d[:n]).values())
    s = max(Counter(d[n:]).values())
    assert min(r, s) < 2 or max(r, s) < 3
    return (r, s)


def marked(t):
    # All choices of the named pairs in the positive construction.
    left, right = ([16 * min(v) + max(v) for v in t[q]] for q in ("direct", "dual"))
    lines = []
    for n in (5, 4):
        for r, c in product(combinations(left, n), combinations(right, 8 - n)):
            w = [*r, *c]
            d = directions(w)
            k = sum((x & y).bit_count() % 2 for x, y in product(d[:n], d[n:]))
            lines.append(" ".join(["trace", str(k), *map(str, w)]))
        lines.append("profile")
    return "\n".join(lines) + "\n"


def run(times=None, inputs=None):
    t = json.loads((inputs / "pentagon.json").read_text())
    with TemporaryDirectory() as d:
        raw, table = traces(Path(d))
        exe = Path(d) / "angular"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-o",
                str(exe),
                str(Path(__file__).with_name("_cellpath.cpp")),
            ]
        )

        def solve(data):
            return [
                tuple(map(int, s.split()))
                for s in check_output([exe], text=True, input=data).splitlines()
            ]

        results = solve(raw)
        golden = Counter(solve(marked(t)))
    outcomes = Counter()
    dense = Counter()
    keep = []
    examples = {}
    for (count, *v), (n, k, r) in zip(table, results, strict=True):
        assert k == count
        outcomes[n, k, r] += 1
        if k < 7:
            continue
        examples.setdefault((n, r), v)
        if r == 15:
            keep.append([n, k, *v])
            if k == n * (8 - n):
                dense[(n, *check_dense(n, v))] += 1
    return {
        "stages": [
            [n, k, [outcomes[n, k, h] for h in range(16)]]
            for n in (5, 4)
            for k in range(n * (8 - n) + 1)
        ],
        "pentagon": [[*key, z] for key, z in sorted(golden.items())],
        "examples": [[*key, z] for key, z in sorted(examples.items())],
        "dense": [[*key, z] for key, z in sorted(dense.items())],
        "remaining": keep,
    }
