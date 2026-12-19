"""All unordered triples of distinct added observation bases."""

import json
from pathlib import Path
from math import comb
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..seventeen import digits as prev
from ..campaign17 import ARCHIVE
from ..nine.matrix import build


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
    cases, solved = map(int, lines.pop(0).split())
    rows = [list(map(int, t.split())) for t in lines]
    total = sum(n for i, j, n, *_ in rows)
    if total != comb(limit - 1, 3):
        raise ArithmeticError("triple weights")
    for loops, f in witnesses:
        for i, j, n, *example in rows:
            if i == j or not n:
                continue

            def price(bs):
                return prev.arrival(
                    [v for b in (*prev.u.BASES, *bs) for v in prev.u.observe(loops, b)], f
                )

            if (
                price(example) != j
                or min(price([a, b]) for a in example for b in example if a < b) != i
            ):
                raise ArithmeticError("original flags")
    return dict(
        limit=limit,
        cases=cases,
        solved=solved,
        total=total,
        strict=sum(n for i, j, n, *_ in rows if i > j),
        transitions=rows,
    )
