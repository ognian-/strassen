"""Cubic ambiguity after filling three different pairs in the five-cube."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..sixtyfour.faces import R, add, face, span
from ._write import emit

TREES = {
    "star": ((0, 1), (0, 2), (0, 3)),
    "path": ((0, 1), (1, 2), (2, 3)),
    "triangle": ((0, 1), (1, 2), (0, 2)),
    "split": ((0, 1), (0, 2), (3, 4)),
}


def offsets(P):
    return [x for x in range(32) if all(not x >> i & 1 for i in P)]


def signatures(P):
    return [
        (i, j, k)
        for i in R
        if all(i not in p for p in P)
        for j, k in combinations(set(R) - {i}, 2)
        if all(len({j, k} & set(p)) == 1 for p in P)
    ]


def simple(x):
    v = next((v for v in range(32) if any(w >> v & 1 for w in x)), None)
    if v is None:
        return False
    seen = {v}
    stack = [v]
    for v in stack:
        near = [v ^ (1 << i) for i, w in enumerate(x) if w >> v & 1]
        if len(near) != 2:
            return False
        for y in near:
            if y not in seen:
                stack.append(y)
                seen.add(y)
    return sum(map(int.bit_count, x)) == 2 * len(seen)


def inputs():
    for name, p in TREES.items():
        a, b, c = p
        X = span([add(face((j, k)), face((j, k), 1 << i)) for i, j, k in signatures(p)])
        for u, v in product(offsets(b), offsets(c)):
            yield name, u, v, X, span([face(a), face(b, u), face(c, v)])


def run():
    order = sorted({add(x, y) for _, _, _, X, Y in inputs() for x in X for y in Y})
    data = "\n".join(" ".join(map(str, x)) for x in order)
    with TemporaryDirectory() as d:
        exe = Path(d) / "fibres"
        execute(
            [
                "g++",
                "-std=c++20",
                "-O2",
                str(Path(__file__).parents[1] / "sixtyfour" / "faces.cpp"),
                "-o",
                str(exe),
            ],
            check=True,
        )
        ans = check_output([exe], text=True, input=data).splitlines()
    result = dict(zip(order, [int(t.split()[0]) for t in ans], strict=True))
    out = {n: {"singles": signatures(p), "table": []} for n, p in TREES.items()}
    for n, u, v, X, Y in inputs():
        failures = [
            [i, j, r]
            for i, x in enumerate(X)
            for j, y in enumerate(Y)
            if (r := result[add(x, y)] - int(not i and simple(y)))
        ]
        safe = [k for k in range(len(X)) if not any(i & k == i for i, _, _ in failures)]
        best = 20 - max(map(int.bit_count, safe)) if safe else -1
        out[n]["table"].append([u, v, best, failures])
    for a in out.values():
        a["prices"] = dict(Counter(str(row[2]) for row in a["table"]))
    return {"fibres": len(order), "placements": out}


if __name__ == "__main__":
    emit(run)
