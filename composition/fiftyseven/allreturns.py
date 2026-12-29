"""Replay a systematic sample at 16 sites and count the full closure of its traces."""

import json
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import decompress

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
    counts, shifts, options = [], [], []
    raw = groups = 0
    for line in out.read_text().splitlines():
        status, *data = line.split()
        z = list(map(int, data))
        if status == "totals":
            raw, span, groups, examined, possible = z
        elif status == "option":
            options.append(z)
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
    assert len(shifts) == 2 and shifts[1][1] == len(options)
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
        "options": options,
    }


def archive():
    j = Path(__file__).with_name("_journeys.json")
    return json.loads(j.read_text())


def source8():
    data = archive()
    raw = decompress(b64decode("".join(data["pairs_deflate_base64"]), validate=True))
    assert data["stopped"] == "21 16 42 3000000001 limit"
    assert len(raw) == 21 * data["kept"]
    assert data["kept"] == data["roots"] // data["stride"]
    assert all(x < 15 and y < 15 for x, y in (divmod(a, 16) for a in raw))
    return (
        data["job"][-1] + 1,
        text(
            [
                ("root", *(int(c, 16) for c in raw[j : j + 21].hex()))
                for j in range(0, len(raw), 21)
            ]
        ),
    )


def reconstruct(folder):
    """Optional independent regeneration of the interrupted stream up to its limit."""
    data = archive()
    jobs = Path(folder) / "jobs.txt"
    jobs.write_text(text(board(8)) + text([data["job"]]))
    solver = compile_solver(folder)
    path = Path(folder) / "stream.txt"
    with path.open("w") as out, jobs.open() as inp:
        check_call([solver], stdin=inp, stdout=out)
    h = sha256()
    checks = iter(source8()[1].splitlines())
    with path.open("rb") as f:
        for i in range(1, data["roots"] + 1):
            b = next(f)
            assert b.startswith(b"root ")
            h.update(b)
            if i % data["stride"] == 0:
                assert b.decode().strip() == next(checks)
        assert f.read().decode().strip() == data["stopped"]
    assert h.hexdigest() == data["root_lines_sha256"] and next(checks, None) is None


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
    data = archive()
    data.pop("pairs_deflate_base64")
    return {"control": c, "collection": data, "sixteen": e}


def run(times, inputs):
    with TemporaryDirectory() as folder:
        return calculate(folder, inputs, times, source8())
