"""Recheck small components and finish the two large ones in C++."""

import json
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from _records import R

from composition.twentyeight.double import tensor

P = Path(__file__).parent
rows = json.loads(Path("artifacts/campaign44/lift.json").read_text())
controls = json.loads((R / "orbits.json").read_text())
original = json.loads(Path("artifacts/campaign43/eleventh.json").read_text())["walks"]
text = []
for i, a, v, move, (_, _, terms) in rows:
    assert tensor(terms) == tensor(original[i][2])
    assert len(terms) == 15 and terms[-1][a] == v
    text += [i, v] + [x for t in terms for x in t[a:] + t[:a]]
with TemporaryDirectory() as d:
    exe = Path(d) / "large"
    check_call(
        ["g++", "-std=c++20", "-O3", "-march=native", str(P / "large.cpp"), "-o", exe]
    )
    out = check_output([exe], input=" ".join(map(str, text)), text=True)
allrows = []
lines = [line for line in out.splitlines() if not line.startswith("short ")]
short = {}
for line in out.splitlines():
    if line.startswith("short "):
        _, i, *z = line.split()
        short.setdefault(int(i), []).append(list(map(int, z)))
for row, prev, line in zip(rows, controls, lines, strict=True):
    data = list(map(int, line.split()))
    (
        i,
        n,
        e,
        m,
        queue,
        hits,
        pairs,
        sep,
        shrunk,
        smallest,
        repaired,
        mask,
    ) = data
    assert row[:2] == prev[:2] and i == row[0]
    assert queue == hits == repaired == mask == 0 and smallest >= 13
    if prev[3] is not None:
        assert (n, e, pairs, sep) == (
            prev[2],
            prev[3],
            prev[5],
            int(prev[8] is not None),
        )
        assert m == shrunk == 0
    if shrunk:
        assert row[1] == 0 and shrunk == len(short[i]) == len(set(map(tuple, short[i])))
    allrows.append(
        dict(
            walk=i,
            axis=row[1],
            states=n,
            moves=e,
            merges=m,
            pending=queue,
            zero_residual=hits,
            outer_pairs=pairs,
            common_dual=bool(sep),
            shorter=shrunk,
            minimum=smallest,
            short_repair=repaired,
        )
    )
fields = [
    "states",
    "moves",
    "merges",
    "pending",
    "zero_residual",
    "shorter",
    "short_repair",
    "common_dual",
]
print(
    json.dumps(
        dict(
            total={f: sum(r[f] for r in allrows) for f in fields},
            cases=allrows,
            short=short,
        ),
        indent=1,
    )
)
