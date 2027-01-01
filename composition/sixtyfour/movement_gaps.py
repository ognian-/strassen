"""Whole terminal search on palette zero, including both neighboring controls."""

import json
from itertools import accumulate, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import movement_fours as f
from ._write import emit


def run():
    skip = f.read("movement_join", 63)["tally"][5]
    assert skip == 6316
    src = Path(f.__file__).with_suffix(".cpp").read_text()
    gate = "B live=0,refl=0,twice=0;"
    assert src.count(gate) == 1
    src = src.replace(gate, f"if(count<={skip}) continue;\n" + gate)
    d, p = next(iter(f.palettes(3)))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "joins"
        check_output(
            ["g++", "-x", "c++", "-std=c++17", "-O3", "-march=native", "-", "-o", exe],
            input=src,
            text=True,
        )
        rows = check_output(
            [exe],
            text=True,
            input=" ".join(map(str, (0, 4, 4, 24000000, *d, *p))) + "\n",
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
                assert (
                    len(dist) == len(set(dist))
                    and sum(f.critical(572, core)) == contacts
                )
                lift = f.placement(core)
                assert lift.get("forced") or lift.get("verified")
                results.append([core, lift])
            pending = []
    assert not pending and len(results) == tally[8] and 0 < tally[5] <= 25029 - skip
    assert tally[3] == 25029 and sum(tally[12:14]) == tally[8]
    controls = json.loads(json.dumps(f.controls()))
    assert controls == f.read("movement_physical", 60)
    return {
        "tally": tally,
        "lifts": results,
        "skip": skip,
        "prefix": skip + tally[5],
        "open": 193152 - tally[5],
        "controls": controls,
    }


if __name__ == "__main__":
    emit(run)
