"""Screen quintuples against every proper quadruple of added bases."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..campaign17 import ARCHIVE
from ..campaign20 import ARCHIVE as XX
from ..nine.matrix import build
from ..seventeen import digits as prev


def run(times, inputs):
    panel = json.loads((ARCHIVE / "digits.json").read_text())
    witnesses = list(prev.controls())
    weights, first, target, limit, ranges = prev.quotient(*witnesses[0])
    if ranges != panel["ranges"] or target != panel["target"]:
        raise ArithmeticError("quotient")
    body = [f"{len(weights)} {target}"]
    for g, n in weights.items():
        body.append(" ".join(map(str, [n, first[g], len(g), *(x for row in g for x in row)])))
    body.extend(panel["decoder"])
    with TemporaryDirectory() as d:
        lines = check_output(
            [build(d, "digits", Path(__file__).parent)], input="\n".join(body) + "\n", text=True
        ).splitlines()
    rows = [list(map(int, line.split())) for line in lines]
    n = sum(v[5] for v in rows)
    weight = sum(v[6] for v in rows)
    ref = json.loads((XX / "digits.json").read_text())
    assert len(rows) == len(weights) and weight == ref["strict"]
    assert [sum(v[i] for v in rows) for i in (3, 4)] == [5 * n, 5 * weight]
    curve = []
    for k in (1, 2, 4, 8, 16, 32, 64, 128, 256, len(rows)):
        curve.append([k, *[sum(v[i] for v in rows[:k]) for i in (5, 6)]])
    return dict(
        strict=n,
        weighted=weight,
        participating=sum(v[3] > 0 for v in rows),
        curve=curve,
        classes=rows,
    )
