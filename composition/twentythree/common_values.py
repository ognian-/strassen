"""Separate identical compiled forms from identical edges on the square."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentytwo.rotations import a, check


def tree(g, points):
    reached = {0}
    out = []
    while len(reached) < len(points):
        options = [
            (x, a.normalize(16, x ^ m))
            for x in sorted(reached)
            for m in g
            if x & m in (0, m)
        ]
        x, y = next((x, y) for x, y in options if y in points and y not in reached)
        reached.add(y)
        out.append([x, y])
    return out


def run(times, inputs):
    panel = json.loads((inputs / "rotations.json").read_text())
    p, q, g = [panel[0][k] for k in ("p", "q", "graphs")]
    assert len(panel) == 16 and all(
        [row[k] for k in ("p", "q", "graphs")] == [p, q, g] for row in panel
    )
    data = [p, q, *(r["z"] for r in panel)]
    for h in g:
        data.extend([len(h), *h])
    with TemporaryDirectory() as d:
        exe = a.build(d, "common_values", Path(__file__).parent)
        lines = check_output(
            [exe], input=" ".join(map(str, data)), text=True
        ).splitlines()
    out = []
    for j, row in enumerate(panel):
        cases = []
        for m in range(1, 16):
            n, *v = map(int, lines[15 * j + m - 1].split())
            assert bool(n) == bool(v) and (not n or len(v) == row["subsets"][0][1] + 1)
            if n:
                for i, h in enumerate(g):
                    if m >> i & 1:
                        check(p, q, row["z"], h, tree(h, v))
            cases.append([m, n, v])
        out.append(dict(z=row["z"], cases=cases))
    return out
