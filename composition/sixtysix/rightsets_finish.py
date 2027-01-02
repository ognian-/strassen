"""Resolve pressure on the remaining second-omission witnesses of commission two."""

import functools
import operator
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfive.rightsets_exits import MAIN, payload, prior, read
from ._write import emit


def run():
    data, _ref = next(t for i, t in enumerate(payload()) if i == 1)
    old = read("rightsets_128", 66)
    groups = [[m for m, *vals in row["lists"] if vals[-2] < 0] for row in old]
    extra = "if(i!=3621){undo(0);continue;}\n"
    for pair, masks in zip((3753, 3565), groups, strict=True):
        extra += f"if(j=={pair}){{\n"
        extra += (
            "static Set V[]={"
            + ",".join(f"(Set({m >> 64})<<64)+{m % 2**64}ULL" for m in masks)
            + "};for(auto q:V)price(q);}\n"
        )
    src = MAIN.replace("price(control,true);", extra + "undo(0);continue;").replace(
        "extra=140", "extra=500"
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "q"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-",
                "-std=c++20",
                "-O1",
                "-I",
                Path(prior.__file__).parent,
                "-o",
                path,
            ],
            text=True,
            input=src,
        )
        result = check_output([path], text=True, input=data)
    H = []
    for line in result.splitlines():
        c, *L = line.split()
        assert c == "C"
        lo, hi, *T = map(int, L)
        assert T[-2] in (-1, 0) and len(T) == 6
        H.append([lo + (hi << 64), *T])
    assert [r[0] for r in H] == functools.reduce(operator.iadd, groups, [])
    out = [H[: len(groups[0])], H[len(groups[0]) :]]
    print([[len(row), sum(v[-2] != 0 for v in row)] for row in out])
    return out


if __name__ == "__main__":
    emit(run)
