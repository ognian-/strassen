"""Condition on physical prefixes before extending a signed observation list."""

from pathlib import Path
from subprocess import check_call

from .allreturns import board, text
from .closing import compile_solver
from .warning import at_wall


def batch(folder, sources, jobs):
    # A source is a periodic word and a bit set of admissible seams.
    f = Path(folder)
    exe = f / "_crossing"
    if not exe.exists():
        exe = compile_solver(folder, "_crossing")
    data = f / "sources"
    result = f / "report"
    formatted = [(len(w), cut, *w) for w, cut in sources]
    data.write_text(text(board(8)) + text([(len(sources),), *formatted, *jobs]))
    with data.open() as a, result.open("w") as b:
        check_call([exe], stdin=a, stdout=b)
    yield from parse(sources, jobs, result.read_text())


def parse(sources, jobs, raw):
    stream = iter(raw.splitlines())
    for k, fee, mode, cap, bound, successes in jobs:
        names = []
        rejected = []
        for line in stream:
            tag, *items = line.split()
            if tag == "result":
                break
            if tag == "reject":
                assert mode == 2
                rejected.append(list(map(int, items)))
                continue
            assert tag == "win"
            j, cut, *suffix = map(int, items)
            assert cut & sources[j][1]
            w = at_wall(cut, sources[j][0])
            route = at_wall(cut, list(sources[j][0][:k]) + suffix)
            assert len(route) <= fee and w[:k] == route[:k]
            names.append((w, route))
        else:
            raise ValueError("missing search result")
        depth, price, test, groups, tried, visits, found = map(int, items[:-1])
        status = items[-1]
        assert (depth, price, test) == (k, fee, mode)
        assert found == len(names)
        expected = (
            "limit" if visits > bound else "hit" if found == successes else "complete"
        )
        assert expected == status
        meta = [k, fee, groups, tried, visits, found, status]
        if mode == 2:
            meta.append(rejected)
        yield meta, names
    assert not list(stream)
