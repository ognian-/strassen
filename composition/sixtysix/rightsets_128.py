"""Commission two, smallest projected faces, second extra omission."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfive.rightsets_exits import MAIN, payload, prior
from ._write import emit


def run():
    data, _ = next(t for i, t in enumerate(payload()) if i == 1)
    src = (
        MAIN.replace("price(control,true);", "if(i!=3621){undo(0);continue;}")
        .replace("for(int k=h;k<=h+1", "for(int k=h+2;k<=h+2")
        .replace("extra=140", "extra=180")
        .replace("undo(from);", "if(names>250)return;undo(from);")
        .replace(
            "auto h=cascade();\n    bool dead",
            "auto h=names<=250?cascade():vector<ii>{};\n    bool dead",
        )
        .replace(
            "allowance=control?120:min(extra,24);",
            "allowance=names>250?0:min(extra,24);",
        )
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
    R = []
    for line in result.splitlines():
        c, *L = line.split()
        if c == "R":
            p, n, r, u, b, y = map(int, L)
            assert not y and r == len(H) == u + b
            R.append(
                {
                    "drop": p,
                    "candidates": n,
                    "consistent": r,
                    "open": u,
                    "excluded": b,
                    "lists": H,
                }
            )
            H = []
        else:
            lo, hi, *T = map(int, L)
            H.append([lo + (hi << 64), *T])
    assert len(R) == 2
    return R


if __name__ == "__main__":
    emit(run)
