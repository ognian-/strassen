"""Price input and transposed output stages on the same ordered product slots."""

import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..campaign19 import ARCHIVE
from ..nine.matrix import build
from ..nineteen import compiler as a


def address(v):
    # The first nonzero coordinate determines the sign. Radix five
    # distinguishes all parent differences, with digits from -2 to 2.
    return sum(x * 5 ** (8 - j) for j, x in enumerate(v))


def improve(exe, rows, base):
    need = a.prev.a.UNIT + rows
    lib = sorted((set(a.overlap.library(need)) | set(a.alphabet(9))) - set(need))
    forms = [*need, *lib]
    raw = " ".join(
        map(str, [len(forms), len(need), base["cost"] - len(rows), *map(address, forms)])
    )
    states, d, *ids = map(int, check_output([exe], input=raw + "\n", text=True).split())
    if d < 0:
        return states, base
    r = a.overlap.solve(need, extra=tuple(forms[i] for i in ids))
    assert len(r["gates"]) == len(rows) + d and d == len(ids)
    return states, dict(cost=len(r["gates"]), gates=r["gates"], outputs=r["outputs"][: len(rows)])


def run(times, inputs):
    log = Counter()
    changes = []

    @lru_cache(None)
    def prepare(axis, rows):
        base = a.prev.prepare(axis, rows)
        log["requests"] += 1
        # A strict gain with one extra gate would use only targets
        # and units. The smaller alphabet already tested those.
        if base["cost"] <= len(rows) + 1:
            log["bounded"] += 1
            return base
        states, r = improve(exe, rows, base)
        log["states"] += states
        if r["cost"] < base["cost"]:
            changes.append(dict(axis=axis, rows=rows, before=base["cost"], after=r["cost"]))
        return r

    with TemporaryDirectory() as d:
        exe = build(d, "compiler", Path(__file__).parent)
        panel = a.prev.run(times, inputs, a.output, prepare)
    old = json.loads((ARCHIVE / "compiler.json").read_text())
    changed = [
        i
        for i, (before, after) in enumerate(zip(old["curves"], panel["curves"], strict=True), 1)
        if [v[:4] for v in before] != [v[:4] for v in after]
    ]
    return dict(
        search=log,
        improved=changes,
        changed_masks=changed,
        counts=panel["counts"],
        example=panel["example"],
        programs=panel["programs"],
    )
