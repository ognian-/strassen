"""Enforce all eight-term trades with even physical support multiplicities."""

import subprocess
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.sixtytwo.jones import (
    ADVANCED,
    FIRST,
    WORDS,
    accepts,
    installation,
    mask,
)

from ._write import emit


def halves(i):
    return f"{i % (1 << 64)} {i >> 64}"


def run():
    rows = {w: mask(w) for w in WORDS}
    inputs = [installation(x, rows) for x in (FIRST, ADVANCED)]
    s = [halves(g[0]) for g, c in inputs]
    by = {}
    for i, w in enumerate(WORDS):
        s.append(
            " ".join(halves(k) for k in (rows[w], inputs[0][1][w], inputs[1][1][w]))
        )
        by.setdefault("".join(sorted(w[-4:])), []).append(i)
    for ids in by.values():
        s.extend(f"{i} {j}" for i, j in combinations(ids, 2))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "pairs"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        lines = subprocess.check_output(
            [exe], input="\n".join(s) + "\n", text=True
        ).splitlines()
    out = [set(), set()]
    for l in lines[:-1]:
        k, *v = map(int, l.split())
        terms = tuple(sorted(WORDS[i] for i in v))
        assert accepts(terms, *inputs[k])
        out[k].add(terms)
    return {
        "counts": list(map(int, lines[-1].split())),
        "survivors": [sorted(g) for g in out],
    }


if __name__ == "__main__":
    emit(run)
