"""Shortest returns. Keep the two physical ends and their shared record."""

from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory
from time import perf_counter

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftysix import itinerary as it
from ..fortyseven.common import past


def compile_solver(folder, source="_closing", directory=None):
    target = Path(folder) / source
    path = (directory or Path(__file__).parent) / (source + ".cpp")
    check_call(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-march=native",
            "-Wall",
            "-Wextra",
            path,
            "-o",
            target,
        ]
    )
    return target


def witness(m, word, cap, closed=True):
    assert word
    trip = list(it.walk(m, it.setup(m)[3], word))
    height = max(t[0] for t in trip)
    assert height <= cap and (not closed or not trip[-1][0])
    rows = [t[1] for t in trip]
    rank = len(rows[0])
    pivots, selected = {}, []
    for k, row in enumerate(rows):
        v = sum((x & 1) << j for j, x in enumerate(row))
        while v:
            h = v.bit_length()
            if h not in pivots:
                pivots[h] = v
                selected.append(k)
                break
            v ^= pivots[h]
    A = Matrix([rows[k] for k in selected])
    det = abs(int(A.det(method="domain-ge"))) if len(selected) == rank else 0
    idx = 1 if det == 1 else abs(int(hermite_normal_form(Matrix(rows).T).det()))
    assert bool(idx % 2) == (len(selected) == rank)
    return {
        "word": word,
        "height": height,
        "dates": selected,
        "determinant": det,
        "index": idx,
        "end": trip[-1][0],
        "inverse": max(map(abs, map(int, A.inv()))) if det == 1 else None,
    }


def decode(m, native, jobs):
    lines = iter(it.inquiry(m, native, jobs))
    for cap, mode, price, limit in jobs:
        roots = []
        for line in lines:
            if not line.startswith("root "):
                break
            assert mode & 16
            roots.append(list(map(int, line.split()[1:])))
        else:
            raise ValueError("solver stopped")
        r, f, length, nodes, status, *word = line.split()
        assert tuple(map(int, (r, f, length))) == (cap, mode, price)
        result = {
            "m": m,
            "cap": cap,
            "mode": mode,
            "price": price,
            "nodes": int(nodes),
            "status": status,
        }
        assert bool(word) == (status == "attained")
        assert (int(nodes) > limit) == (status == "limit")
        if word:
            assert len(word) <= price
            result["witness"] = witness(m, list(map(int, word)), cap)
        if mode & 16:
            result["roots"] = roots
        yield result
    assert not list(lines)


def boards():
    # 1 binary, 2 advance only from home, 4 and 8 keep all interchanges
    # and all physical starts respectively, 16 enumerate representatives.
    yield 3, [(1, 0, 0, 200), (1, 12, 2, 200)]
    yield (
        5,
        [(r, b, t, 3_000_000) for r in (4, 5) for t in (8, 10) for b in (0, 1, 2, 12)],
    )
    yield 6, [(3, b, t, 100000) for t in (4, 6) for b in (0, 1, 2, 12)]
    yield (
        7,
        [
            (14, 0, 28, 2_000),
            (14, 2, 28, 10_000_000),
            (12, 0, 30, 2_000_000),
            (12, 1, 30, 2_000_000),
            (13, 1, 30, 100_000),
            (15, 16, 30, 4_000_000),
        ],
    )
    yield (
        8,
        [
            (18, 0, 36, 100),
            (18, 2, 36, 10_000),
            (19, 0, 38, 40_000),
            (19, 12, 38, 3_300_000),
            (20, 0, 40, 10_000_000),
            (13, 1, 40, 10_000_000),
            (13, 1, 42, 30_000_000),
        ],
    )


def run(times, inputs):
    evidence = []
    with TemporaryDirectory() as d:
        native = compile_solver(d)
        for m, jobs in boards():
            start = perf_counter()
            for item in decode(m, native, jobs):
                assert item["status"] != "limit", item
                evidence.append(item)
            times[str(m)] = perf_counter() - start
    control = next(x for x in past(56, "itinerary")["frontier"] if x["m"] == 7)
    high = next(x for x in control["runs"] if x["cap"] == 10)
    old = witness(7, high["closed"]["moves"], 10)
    assert old["index"] == 1 and len(old["word"]) == 32
    return {"runs": evidence, "control": old}
