"""Reopen the nine-offer 3407 controls with greater depth and a bounded search."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._write import emit
from .rightsets_exits import MAIN, payload, prior


def run():
    source = (
        MAIN.replace("depth>=6", "depth>=18")
        .replace("control?120", "control?360")
        .replace("x<0?5", "x<0?13")
        .replace("Y.size()>=5", "Y.size()>=13")
        .replace(
            "price(control,true);", "if(i==3407)price(control,true);undo(0);continue;"
        )
    )
    S, details = list(payload())[1]
    with TemporaryDirectory() as d:
        path = Path(d) / "control"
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
            input=source,
        )
        rows = check_output([path], text=True, input=S).splitlines()
    result = []
    assert len(rows) == 3
    for line, p in zip(rows, details["rows"][:3], strict=True):
        assert line.startswith("C ")
        a, b, _, c, n, dead, status, steps, *W = map(int, line.split()[1:])
        assert not dead and (not W or status == 1)
        if W:
            assert len(W) == 4129 and len(set(W)) <= 128
            lines = [list(map(int, t.split())) for t in S.splitlines()]
            P = lines[4130][0]
            Q = lines[4131 + P : 4131 + P + 81]
            assert all(W[i] == k for i, k in lines[4131 : 4131 + P])
            assert all(
                W[i] == k for j, (i, k) in enumerate(Q) if (a + (b << 64)) >> j & 1
            )
            M = {}
            for i, _, _, _, *V in lines[1:4130]:
                if i not in p["pair"]:
                    for x, y in zip(V[::2], V[1::2], strict=True):
                        assert M.setdefault((W[i], x), W[y]) == W[y]
        result.append([p["pair"], c, n, status, steps, W])
    return result


if __name__ == "__main__":
    emit(run)
