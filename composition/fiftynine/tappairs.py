"""A common released address gives independent split variables after summing pairs."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._units import U, population, sample, units
from .blind import verify

PAIRS = ((0, 2), (1, 4), (3, 6), (5, 7))
SIGNS = (
    (-1, -1, -1, -1),
    (-1, -1, 1, 0),
    (-1, 1, 0, 1),
    (-1, 1, 1, -1),
    (-1, 0, -1, 1),
    (0, -1, 1, 1),
)
BASE = (6, 27, 58, 87, 23, 7, 92, 9)
TARGET = (1, 23, 49, 59, 61, 9, 87, 7)


def groups():
    moves = [tuple(U.index(a * r % 30) for a in U) for r in U]
    assert all(
        tuple(sorted(tuple(sorted((m[i], m[j]))) for i, j in PAIRS)) == PAIRS
        for m in moves
    )
    assert {tuple(sorted(m[i] for i in PAIRS[0])) for m in moves} == set(PAIRS)
    assert any(all(m[i] == j and m[j] == i for i, j in PAIRS) for m in moves)
    points = population()
    axis = units()
    X = [tuple(axis[x] for x in row) for row in points]
    one = {
        tuple(v[2] for v in row): i
        for i, row in enumerate(X)
        if all(not any(v[:2] + v[3:]) for v in row)
    }
    R = {(0,) * 8}
    for v in SIGNS:
        for t in (1, 2, -1, -2):
            vals = [0] * 8
            for (i, j), z in zip(PAIRS, v, strict=True):
                vals[i] = vals[j] = t * z
            R.add(tuple(vals))
    assert set(one) == R and len(R) == 25

    def tied(pairs):
        records = {}
        for i, row in enumerate(X):
            for j in range(-1, 8):
                V = list(row)
                if j >= 0:
                    V[j] = (0,) * 5
                for a, b in pairs:
                    V[a] = tuple(x + y for x, y in zip(V[a], V[b], strict=True))
                    V[b] = (0,) * 5
                c = records.setdefault(tuple(V), [i, j])
                if c[0] != i:
                    return [c, [i, j]]

    single = [(pair, tied([pair])) for pair in combinations(range(8), 2)]
    assert tuple(p for p, r in single if r is None) == PAIRS
    double = [(p, tied(p)) for p in combinations(PAIRS, 2)]
    assert all(r for p, r in double)
    return {"axis": sorted(one.values()), "single": single, "double": double}


def run(times=None, inputs=None):
    raw = sample(4097)
    d = groups()
    d.update(
        {
            "solution": TARGET,
            "upper": sum(TARGET),
            "size": verify(TARGET),
            "counts": [],
            "first": [],
            "local": [],
            "winners": [],
        }
    )
    limit = 148
    with TemporaryDirectory() as td:
        path = Path(td) / "pairs"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-o",
                str(path),
                str(Path(__file__).with_name("_tappairs.cpp")),
            ]
        )
        local = check_output(
            [path, "8", "local"],
            input=raw + "\n" + " ".join(map(str, BASE)) + "\n",
            text=True,
        )
        for t in local.splitlines():
            kind, i, j, v = t.split()
            assert kind == "local"
            d["local"].append(list(map(int, [i, j, v])))
        table = check_output([path, str(limit)], input=raw, text=True)
    for t in table.splitlines():
        kind, *w = t.split()
        if kind == "weight":
            v = list(map(int, w))
            assert sum(v) == limit
            images = {tuple(v[U.index(t * x % 30)] for x in U) for t in U}
            assert all(q not in images for q, n, d0 in d["winners"])
            size = verify(v)
            d["winners"].append((tuple(v), len(images), size))
            continue
        assert kind in ("axis", "count")
        d["counts" if kind == "count" else "first"].append(list(map(int, w)))
    assert [row[0] for row in d["counts"]] == list(range(8, limit + 1))
    assert d["winners"]
    return d
