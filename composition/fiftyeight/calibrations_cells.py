"""Unmarked Walsh rectangles with exactly four invertible sign cells."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import voidcells as old
from ..fiftyseven._magnitudes import cells, magnitude, signed_graph
from ..fortyseven.common import past


def census():
    source = Path(old.__file__).with_name("_singular.cpp").read_text()
    assert source.count("w <= 3") == source.count("auto &R = counts[w];") == 1
    source = source.replace("w <= 3", "w == 4").replace(
        "auto &R = counts[w];", "if (w != 4) return;\n    auto &R = counts[w];"
    )
    with TemporaryDirectory() as d:
        (Path(d) / "_rect.cpp").write_text(source)
        path = old.compile_solver(d, "_rect", Path(d))
        lines = check_output([path], text=True, input="5 3\n4 4\n").splitlines()
    V = past(57, "voidcells")
    pending = []
    out = []
    for line in lines:
        if line.startswith("trace"):
            pending.append(list(map(int, line.split()[2:])))
        elif line.startswith("profile"):
            n = int(line.split()[1])
        else:
            assert line.split()[0] == "4"
            counts = list(map(int, line.split()[1:5]))
            assert counts == V[len(out) + 1]["stages"][4][1]
            rows = []
            for w in pending:
                _, M = cells(n, w)
                assert sum(r[3] for r in M.values()) == 4
                # The inherited parametrisation assumes a singular edge on
                # the first row. Such a row always exists at these sizes.
                row = sorted(
                    range(n), key=lambda i: sum(M[i, j][3] for j in range(n, 8))
                )
                W = [w[i] for i in row] + w[n:]
                answer, rank = magnitude(n, W)
                rows.append([W, answer, rank, signed_graph(n, W)[2]])
            out.append({"rows": n, "counts": counts, "lists": rows})
            pending = []
    return out


def run(times, inputs):
    result = census()
    assert [x["rows"] for x in result] == [5, 4]
    return result
