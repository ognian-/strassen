"""Both complete address populations at exactly five invertible Walsh cells."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyeight.calibrations_classes import key
from ..fiftyseven import voidcells as old
from ..fiftyseven._magnitudes import cells, magnitude, signed_graph
from ..fortyseven.common import past


def census(count=5):
    source = Path(old.__file__).with_name("_singular.cpp").read_text()
    assert source.count("w <= 3") == source.count("auto &R = counts[w];") == 1
    source = source.replace("w <= 3", f"w == {count}").replace(
        "auto &R = counts[w];", f"if (w != {count}) return;\n    auto &R = counts[w];"
    )
    with TemporaryDirectory() as d:
        (Path(d) / "_rect.cpp").write_text(source)
        path = old.compile_solver(d, "_rect", Path(d))
        lines = check_output([path], text=True, input="5 3\n4 4\n").splitlines()
    V = past(57, "voidcells")
    pending = []
    for line in lines:
        head, *vals = line.split()
        if head == "trace":
            assert int(vals[0]) == count
            pending.append(list(map(int, vals[1:])))
        elif head == "profile":
            n, m, _o, total = map(int, vals)
            assert m == 8 - n and (n, m) in ((5, 3), (4, 4))
            assert total == old.matchings(n)
        else:
            assert int(head) == count
            counts = list(map(int, vals[:4]))
            assert counts == V[6 - n]["stages"][count][1]
            yield n, counts, pending
            pending = []
    assert not pending


def classify(n, words):
    classes = {}
    statuses = Counter()
    dims = Counter()
    for w in words:
        _, M = cells(n, w)
        row = sorted(range(n), key=lambda i: sum(M[i, j][3] for j in range(n, 8)))
        W = [w[i] for i in row] + w[n:]
        status, _r = magnitude(n, W)
        statuses[status] += 1
        if status == "possible":
            label = key(n, W)
            dim = signed_graph(n, W)[2]
            group = classes.setdefault(label, [dim, []])
            assert group[0] == dim
            group[1].append(W)
    for dim, items in classes.values():
        dims[dim] += 1
    return {
        "statuses": dict(statuses),
        "dimensions": sorted(dims.items()),
        "classes": list(classes.values()),
    }


def run(times=None, inputs=None):
    panels = []
    for n, counts, words in census():
        assert all(sum(x[3] for x in cells(n, w)[1].values()) == 5 for w in words)
        panels.append(
            {"n": n, "stages": counts, "words": len(words), **classify(n, words)}
        )
    assert [g["n"] for g in panels] == [5, 4]
    return panels
