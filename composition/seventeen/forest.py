"""Which reusable forms survive an optimal rebuild at the same product slots?"""

import json
from collections import Counter
from ..campaign9 import ARCHIVE
from ..eight.corrections import variants
from ..seven.forest import verify
from ..six.overlap import library, optimize_alphabet, orient, trace, Circuit


def describe(program, rows):
    values = trace(program, rows)
    rev = program.transpose(9)
    trace(rev, tuple(zip(*rows)))
    counts = Counter(abs(x) for g in program.gates for x in g)
    counts.update(map(abs, program.outputs))
    table = []
    for j, w in enumerate(values[9:], 10):
        if not counts[j]:
            raise ArithmeticError("dead")
        table.append([j, orient(w), counts[j]])
    return table


def split(program, wire):
    # Rebuild a shared sum at each use, retaining its two parents.
    refs = {i: i for i in range(1, 10)}
    gates = []

    def emit(a, b):
        gates.append((read(a), read(b)))
        return 9 + len(gates)

    def read(j):
        if j < 0:
            return -read(-j)
        if j == wire:
            return emit(*program.gates[j - 10])
        return refs[j]

    for j, g in enumerate(program.gates, 10):
        if j != wire:
            refs[j] = emit(*g)
    return Circuit(0, gates, [read(j) for j in program.outputs])


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    out = {}
    for name, h in variants():
        record = panel[name]
        stages = []
        for axis, (rows, r) in enumerate(zip(zip(*h), record["stages"], strict=True)):
            base = Circuit(0, r["one"]["gates"], r["one"]["outputs"])
            before = describe(base, rows)
            lib = library(rows)
            lib.extend(sorted({w for j, w, n in before} - set(lib)))
            result = optimize_alphabet(rows, lib, base, 1000000)
            q = Circuit(0, result["gates"], result["outputs"])
            after = describe(q, rows)
            reused = {w for _, w, n in after if n > 1}
            lost = [[j, w, n] for j, w, n in before if n > 1 and w not in reused]
            stage = dict(
                gates=q.gates,
                outputs=q.outputs,
                states=result["states"],
                old=r["one"]["after"],
                after=result["reversed"] if axis == 2 else len(q.gates),
                retained=sum(n > 1 and w in reused for _, w, n in before),
                lost=lost,
                new=[
                    [j, w, n]
                    for j, w, n in after
                    if n > 1 and w not in {v for _, v, t in before if t > 1}
                ],
            )
            if name == "smirnov-2":
                stage.update(before=before, rebuilt=after)
                for j, w, n in before:
                    if n < 2:
                        continue
                    dup = split(base, j)
                    describe(dup, rows)
                    if len(dup.gates) != len(base.gates) + n - 1:
                        raise ArithmeticError("fanout")
            stages.append(stage)
        out[name] = dict(old=record["one"], cost=verify(stages), stages=stages)
    return out
