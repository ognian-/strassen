"""From the strassen root: PYTHONPATH=. python -B /path/to/panel.py"""

import json
from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from composition.fortyfour.compiler import c, pairs

P = Path(__file__).parent
trials = json.loads(Path("artifacts/campaign44/compiler.json").read_text())
controls = [14, 142, 194]
text = []
seeds = [1, 2, 3]
for k in seeds:
    ids = list(range(1, 67))
    Random(k).shuffle(ids)
    text += ids
base = next(iter(c.schedules()))[2]
for j, (a, b, plan) in enumerate(pairs(base)):
    assert [a, b] == trials[j][:2]
    if not trials[j][3][0][1][-1][-1]:
        continue
    text.extend([j, len(plan["outputs"])])
    for _, x, y in plan["ops"]:
        text.extend((abs(x), abs(y)))
    text.extend(map(abs, plan["outputs"]))
with TemporaryDirectory() as d:
    exe = Path(d) / "ordered"
    check_call(
        ["g++", "-std=c++20", "-O3", "-march=native", str(P / "ordered.cpp"), "-o", exe]
    )
    out = check_output([exe], input=" ".join(map(str, text)), text=True)
records = {}
for line in out.splitlines():
    j, n, m, *t = map(int, line.split())
    rows = [t[k : k + 3] for k in range(0, len(t), 3)]
    gold = [q[1][-1][2] for q in trials[j][3]]
    assert rows[-1][1:] == gold and len(rows) == 6
    assert all(rows[0][i] <= z[i] <= rows[-1][i] for z in rows for i in [1, 2])
    records[j] = [n, m, rows]
assert len(records) == 154
summary = []
for group in [controls, [j for j in records if j not in controls], list(records)]:
    result = []
    for k in range(6):
        lines = [records[j][-1] for j in group]
        errors = [[v[-1][i] - v[k][i] for i in (1, 2)] for v in lines]
        result.append(
            dict(
                states=sum(v[k][0] for v in lines),
                both=sum(not any(x) for x in errors),
                exact=sum(t == 0 for x in errors for t in x),
                shortfall=sum(map(sum, errors)),
                worst=max(map(max, errors)),
            )
        )
    summary.append([len(group), result])
print(
    json.dumps(dict(controls=controls, seeds=seeds, summary=summary, records=records))
)
