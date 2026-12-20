"""Feed every retained crossing program back into the price-sensitive decoder."""

import json
from fractions import Fraction

from .compiler import verify
from .dispatch import ARCHIVE, charges, envelope, indices, matrix, schoolbook, signed
from .fold import analyze


def expand(program):
    # All unrequested outputs get ordinary direct dots, with separate physical slots.
    ops = program["ops"].copy()
    outputs = dict(zip(indices(program["mask"]), program["outputs"], strict=True))
    for i in indices(511 ^ program["mask"]):
        j = len(ops)
        ops.extend([["*", 1 + 3 * (i // 3) + h, 10 + 3 * h + i % 3] for h in range(3)])
        ops.extend([["+", 19 + j, 20 + j], ["+", 22 + j, 21 + j]])
        outputs[i] = 23 + j
    r = dict(mask=511, outputs=[outputs[i] for i in range(9)], ops=ops)
    verify(r)
    cones = [0] * 19
    for i, (op, a, b) in enumerate(ops):
        cones.append((1 << i) | cones[abs(a)] | cones[abs(b)])
    return r, [cones[abs(v)] for v in r["outputs"]]


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    programs = [signed(panel, row) for row in panel["results"]]
    rays = [matrix(panel, r) for r in panel["results"]]
    front = json.loads((inputs / "compiler.json").read_text())["front"]
    for r, cone in [schoolbook(), *(expand(g["program"]) for g in front)]:
        programs.append(r)
        rays.append(cone)
    data = charges(programs, rays)
    z = envelope(times, programs, data)
    result = analyze(z["before"])
    early = 150
    improvements = []
    for j, x in enumerate(z["rates"]):
        v = Fraction(x)
        rows = []
        for m, menu in enumerate(z["before"][j]):
            if menu & ((1 << early) - 1):
                continue
            i = next(indices(menu))
            a, b = data[m][i]
            gap = min(
                (c - a) * v.denominator + (d - b) * v.numerator
                for c, d in data[m][:early]
            )
            assert gap > 0
            rows.append([m, i, str(Fraction(gap, v.denominator))])
        improvements.append(rows)
    return dict(
        breaks=z["breaks"],
        rates=z["rates"],
        failures=z["failures"],
        improvements=improvements,
        states=result["states"],
        edits=result["transitions"],
        labels=result["decoder"],
        stream=z["stream"],
    )
