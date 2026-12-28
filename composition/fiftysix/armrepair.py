"""Partial damage followed by a whole ordinary lane retirement."""

from pathlib import Path
from shutil import which
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour.laneprices import price
from ..fiftyfour.pressure import split
from ..fiftythree.relays import oracle, physical, series


def stocks(a, b, f):
    yield 0, (a, b, f)
    for c in range(2):
        u = [a, b, f - 1]
        u[c] += 1
        yield c + 1, tuple(u)
        for j in range(4):
            q = u.copy()
            if j < 3 and (a, b, f - 1)[j] == 0:
                continue
            q[c if j == 3 else j] -= 1
            yield 3 + 4 * c + j, tuple(q)


def asks():
    for s in range(1, 7):
        yield ("ABABA" + "aBABA" * (s - 1), 3, 1, 1, 2)
    for h in range(2, 7):
        for f in (1, 2):
            yield ("A" + "B" * h + "A", h, 0, h + 1 - f, f)
    w = physical()
    assert w == "BBBBAAAA" * 4
    for h in range(2, 7):
        for tot in (h, h + 1):
            bound = tot - 1 - min(4, h)
            for a in range(bound + 1):
                for b in range(bound + 1):
                    yield w, h, a, b, tot - a - b


def check(task, z):
    w, h, a, b, f = task
    assert len(z) == 65
    frozen, hidden, told, *allcases = [z[i : i + 5] for i in range(0, len(z), 5)]

    def at(m):
        return allcases[(m - 1) * 5 if m < 3 else 1 + (m - 3) // 4 * 5 + (m - 3) % 4]

    trace = series(w.split("a")[0], h)
    _, assign = oracle(trace)
    masks = []
    for m, (x, y, u) in stocks(a, b, f):
        t = assign(x, y, u)
        if len(trace) < 11:
            static, _ = split(trace, x, y, u + 1)
            assert bool(static) == (t is not None)
        v = at(m) if m else [0] * 5
        assert v[0] >= 0 and (t is None or v[:3] == [0] * 3)
        masks.append([m, [x, y, u], t, v[:3]])

    def tag(vals):
        return vals[:3] + [[i for i in range(11) if val >> i & 1] for val in vals[3:]]

    known = [max(q[i] for m, p, t, q in masks) for i in range(3)]
    assert all(0 <= known[i] <= told[i] <= hidden[i] for i in range(3))
    return {
        "case": task,
        "price": price(a, b, f),
        "static_failed": [m for m, p, t, q in masks if t is None],
        "endpoints": masks,
        "known": known,
        "told": tag(told),
        "hidden": tag(hidden),
        "restricted": tag(frozen),
    }


def run(times, inputs):
    data = list(asks())
    with TemporaryDirectory() as d:
        path = Path(d) / "game"
        check_call(
            [
                which("clang++") or "g++",
                "-std=c++20",
                "-O2",
                Path(__file__).with_name("_partial.cpp"),
                "-o",
                path,
            ]
        )
        raw = "".join(" ".join(map(str, x)) + "\n" for x in data)
        rows = check_output([path], text=True, input=raw).splitlines()
    out = [check(t, list(map(int, y.split()))) for t, y in zip(data, rows, strict=True)]
    return {"cases": out}
