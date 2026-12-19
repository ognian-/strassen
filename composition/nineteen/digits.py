"""Screen quadruples against every proper triple of added bases."""

import json
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..campaign17 import ARCHIVE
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
    cases, solved, minimal = map(int, lines.pop(0).split())
    rows = [list(map(int, t.split())) for t in lines]
    total = sum(n for i, j, n, *_ in rows)
    poly = [1, 0, 0, 0, 0]
    for n in weights.values():
        for k in range(4, 0, -1):
            poly[k] += n * poly[k - 1]
    if total != poly[-1] or cases != comb(len(weights), 4):
        raise ArithmeticError("class weights")
    for loops, f in witnesses:
        for i, j, n, *example in rows:
            if i == j or not n:
                continue

            def price(bs):
                return prev.arrival(
                    [v for b in (*prev.u.BASES, *bs) for v in prev.u.observe(loops, b)], f
                )

            if price(example) != j or min(price(v) for v in combinations(example, 3)) != i:
                raise ArithmeticError("original flags")
    return dict(
        limit=limit,
        cases=cases,
        solved=solved,
        distinct_class_weight=total,
        repeated_class_weight=comb(limit - 1, 4) - total,
        minimal_triples=minimal,
        strict=sum(n for i, j, n, *_ in rows if i > j),
        transitions=rows,
    )
