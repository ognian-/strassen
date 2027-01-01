"""Remaining two-four-gap roots with physical contact tests at both gaps."""

import json
from itertools import accumulate, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import movement_fours as f
from ._write import emit

# Previously completed prefixes, in the unaltered LIX ordering.
SKIP = (25029, 174, 178, 160, 166, 138, 2506, 2047)


def panel(exe, index, dim, palette):
    rows = check_output(
        [exe],
        text=True,
        input=" ".join(map(str, (index, 4, 4, 80000000, *dim, *palette))) + "\n",
    ).splitlines()
    tally = list(map(int, rows[-2].split()))
    print(tally, flush=True)
    pending = []
    results = []
    for row in rows[:-2]:
        tag, *rest = row.split()
        n, *w = map(int, rest)
        if tag == "w":
            assert w[0] == 17 == len(w[1:])
            pending.append((n, w[1:]))
        else:
            assert tag == "s"
            small = [n, *w]
            for contacts, path in pending:
                core = [path, small[:4], small[4:]]
                dist = [
                    b - a
                    for word in core
                    for a, b in combinations(accumulate(word, initial=0), 2)
                ]
                gaps = f.critical(572, core)
                assert len(dist) == len(set(dist)) and sum(gaps) == contacts
                lift = f.placement(core)
                assert lift.get("forced") or lift.get("verified")
                results.append([core, gaps, lift])
            pending = []
    assert not pending and len(results) == tally[8] and sum(tally[12:14]) == tally[8]
    assert tally[5] == tally[3] - SKIP[index]
    return {"earlier": SKIP[index], "record": tally, "lifts": results}


def run():
    assert f.read("movement_gaps", 64)["open"] == 174439
    src = Path(f.__file__).with_suffix(".cpp").read_text()
    gate = "B live=0,refl=0,twice=0;"
    assert src.count(gate) == 1
    skip = "constexpr int skip[]={" + ",".join(map(str, SKIP)) + "};"
    src = src.replace(gate, skip + "if(count<=skip[index]) continue;\n" + gate)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "joins"
        check_output(
            ["g++", "-x", "c++", "-std=c++17", "-O3", "-march=native", "-", "-o", exe],
            input=src,
            text=True,
        )
        roots = [
            panel(exe, i, d, p) for i, (d, p) in enumerate(f.palettes(3)) if 1 <= i <= 7
        ]
    assert sum(r["record"][5] for r in roots) == 174439
    controls = json.loads(json.dumps(f.controls()))
    assert controls == f.read("movement_physical", 60)
    return {"roots": roots, "controls": controls}


if __name__ == "__main__":
    emit(run)
