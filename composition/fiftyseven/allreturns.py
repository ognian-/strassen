"""Enumerate the complete minimum at 16 sites by traces of legal exchanges."""

from hashlib import sha256
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftysix import itinerary as it
from ..fiftysix.rebase import evaluate
from ..fortyseven.common import get
from .closing import compile_solver

REQUIRES = ("closing", "origins")


def board(m):
    radii = [r for r, _ in it.om.geometric(m)]
    X = it.setup(m)[3]
    yield (m, len(radii), len(X), *radii)
    for k, v in sorted(X.items()):
        yield (k, *v)


def text(table):
    return "".join(" ".join(map(str, row)) + "\n" for row in table)


def count(m, native, source, folder):
    directory = Path(folder)
    words = directory / "traces.input"
    _, rows = source
    length = 30 if m == 7 else 42
    words.write_text(text(board(m)) + str(length) + "\n" + rows)
    out = directory / "counts.txt"
    with words.open() as f, out.open("w") as g:
        check_call([native], stdin=f, stdout=g)
    counts, shifts = [], []
    raw = groups = 0
    for line in out.read_text().splitlines():
        status, *data = line.split()
        z = list(map(int, data))
        if status == "totals":
            raw, span, groups, examined, possible = z
        elif status == "count":
            h, b, num, *word = z
            rank = None
            if word:
                v, r, a, rank = evaluate(m, word, it.setup(m)[3])
                assert (
                    len(word) == length
                    and (h, a) == (v, b)
                    and r == len(it.om.geometric(m))
                )
            counts.append([h, b, num, word, rank])
        else:
            assert status == "shift"
            r, total, mask, *word = z
            if word:
                assert len(word) == length and mask and total
                first = [v for i, v in enumerate(word) if mask >> i & 1]
                rest = [v for i, v in enumerate(word) if not mask >> i & 1]
                assert evaluate(m, rest + first, it.setup(m)[3])[1] == r
            shifts.append([r, total, mask, word])
    assert raw and raw == rows.count("root ") and groups > 0
    assert len(shifts) == 2
    return {
        "visits": source[0],
        "roots": raw,
        "ordered_roots": sha256(rows.encode()).hexdigest(),
        "traces": span,
        "symmetry_classes": groups,
        "proper": examined,
        "passed_support": possible,
        "orders": sum(r[2] for r in counts),
        "peak_binary": counts,
        "shifts": shifts,
    }


def source8(folder, seconds):
    f = Path(folder) / "roots.txt"
    run = compile_solver(folder)
    start = perf_counter()
    job = (21, 16, 42, 3_000_000_000)
    jobs = Path(folder) / "jobs.txt"
    jobs.write_text(text(board(8)) + text([job]))
    with f.open("w") as out, jobs.open() as inp:
        check_call([run], stdin=inp, stdout=out)
    seconds["enumerate"] = perf_counter() - start
    return parse(f)


def parse(path):
    head, tail = path.read_text().rstrip().rsplit("\n", 1)
    cap, mode, length, nodes, status = tail.split()
    assert [int(cap), int(mode), int(length), status] == [21, 16, 42, "complete"]
    return int(nodes), head + "\n"


def calculate(folder, inputs, times, eight):
    seven = next(r for r in get("closing", inputs)["runs"] if r["mode"] == 16)
    roots = text([("root", *w) for w in seven["roots"]])
    native = compile_solver(folder, "_tracelist")
    c = count(7, native, (seven["nodes"], roots), folder)
    ref = get("origins", inputs)["7"]
    assert c["orders"] == ref["orders"] and c["traces"] == ref["traces"]
    assert c["proper"] * 4 == ref["proper_ideals"]
    assert c["shifts"][0][1] * 4 == sum(z for r, _, z in ref["shift_ranks"] if r == 21)
    assert c["shifts"][1][1] == len(ref["full"]) == 0
    start = perf_counter()
    e = count(8, native, eight, folder)
    times["traces"] = perf_counter() - start
    return {"control": c, "sixteen": e}


def run(times, inputs):
    with TemporaryDirectory() as folder:
        return calculate(folder, inputs, times, source8(folder, times))
