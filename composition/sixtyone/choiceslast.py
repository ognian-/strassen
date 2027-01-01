"""The unresolved question after four-edit relaxation at 80 million calls."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive.stopaddress import games
from ..fiftysix._datescope import instance
from ..sixty.choicesbase import emit


def run():
    it = games()
    next(it)
    _, A, V, T = next(it)
    rows, n = instance(V, A)
    stream = [(len(rows), n, len(T), 10), *rows, *T]
    with TemporaryDirectory() as d:
        exe = Path(d) / "last"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output(
            [str(exe)],
            input="".join(" ".join(map(str, row)) + "\n" for row in stream),
            text=True,
        )
    return {"limit": 10000000, "root": 27, "negative": list(map(int, result.split()))}


if __name__ == "__main__":
    emit(run)
