"""Protect the entire 32-swap prefix without knowing which reading will be lost."""

from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftysix import highroute as hr
from ..fiftysix._signed import setup
from ..fortyseven.common import get
from ._coverage import Tests
from ._defect import Dual
from .closing import compile_solver

REQUIRES = ("erased",)


def packet(t):
    yield [13, len(t.requirements), len(t.rows)]
    for s, a in sorted(t.rows.items()):
        z = t.dual.read(a)
        n = t.encode(z)
        yield [s, n & ((1 << 64) - 1), n >> 64, z.odd]


def check(dual, rows, word, suffix):
    result = hr.trail(tuple(word) + tuple(suffix), rows, 13)
    assert result
    readings = [dual.read(a) for a in result[0][len(word) :]]
    for i in range(-1, 30):
        state = (0, 0)
        for a in readings:
            state = dual.advance(i, state, a)
            if state is None:
                break
        assert state is None
    return sum(a.odd for a in readings)


def proof(t, native, ends):
    jobs = [(debt, e) for e in ends for debt in (1, 2)]
    stream = [*packet(t), *[[6, 10, d, *e["order"]] for d, e in jobs]]
    data = "".join(" ".join(map(str, row)) + "\n" for row in stream)
    lines = iter(check_output([native], input=data, text=True).splitlines())
    records = []
    for debt, e in jobs:
        visits = []
        for line in lines:
            purpose, k, count, size, *word = map(int, line.split())
            assert purpose == debt and k == 6 + len(visits)
            visits.append(count)
            if size >= 0:
                assert size == k == len(word)
                break
        else:
            raise AssertionError("no completion within cap")
        number = check(t.dual, t.rows, e["word"], word)
        assert number >= debt
        records.append([debt, word, number, visits])
    assert not list(lines)
    return records


def run(times, inputs):
    old = get("erased", inputs)
    rows = setup(8)[3]
    dual = Dual([tuple(x) for x in old["B"]])
    t = Tests(dual, rows)
    with TemporaryDirectory() as d:
        result = proof(t, compile_solver(d, "_insure"), old["ends"])
    # Independent dominance traversal at the first two physical orders.
    control = [
        t.price(tuple(e["order"]), e["height"], limit=6) for e in old["ends"][:2]
    ]
    return {
        "signatures": t.raw,
        "limits": t.limit,
        "essential": t.requirements,
        "cases": result,
        "control": control,
    }
