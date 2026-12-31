"""Measure four newly admitted cases beside four prior delivery clocks."""

from collections import defaultdict
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven.choicesbase import past
from ..fiftysix.tripleclock import TAIL, WIDTH, build, report
from ..twentyeight import exchange as e


def rows(case, table):
    G = e.graph(case)
    adj = defaultdict(list)
    arcs = []
    for i, j, fees in e.edges(case):
        assert fees[1] == 1
        adj[i].append(j)
        arcs.append([i, j, 1, e.old.old.ALPHABET.index(G["labels"][i, j][case[2]])])
    root = G["root"]
    paths = [(root,)]
    for _ in range(6):
        paths = [(*p, y) for p in paths for y in adj[p[-1]] if len(p) < 2 or y != p[-2]]
    assert paths == sorted(paths) and len(paths) == 18750
    yield [len(table), root, case[3], len(arcs), 28, 28, 6]
    yield from table
    yield from arcs
    yield [len(paths)]
    for p in paths:
        yield p[1:]


def run():
    old = past(56, "tripleclock")
    panel = past(28, "exchange")["rows"]
    fresh = [q for q in panel if q["targets"]["late1"][1][0][0] - q["base"][1] > 22]
    assert len(fresh) == 4 and all(
        q["base"][1] == 2 and q["targets"]["late1"][1][0][0] == 28 for q in fresh
    )
    cases = [q["case"] for q in fresh] + [q[0] for q in old if q[0][-1] == 11]
    table = e.blocks("late1")[0]
    data = (
        "\n".join(
            " ".join(map(str, row))
            for case in cases
            for row in rows(tuple(case), table)
        )
        + "\n"
    )
    with TemporaryDirectory() as folder:
        exe = build(folder, "extend", None)
        outputs = check_output([exe], input=data, text=True).splitlines()
    out = []
    for case, line in zip(cases, outputs, strict=True):
        _, *logs = line.rsplit(None, TAIL)
        n, t, peak, m, w, *log = map(int, logs)
        assert n == 23 and t > 0 and m > 0 and peak == 3 * 16464 and w == 3 * 2058
        lanes = [report(log[i * WIDTH : (i + 1) * WIDTH], n)[0] for i in range(4)]
        if case[3] == 11:
            assert [case, n, lanes] in old
        prices = []
        for _n, _first, _use, low, high, tape in lanes:
            tariff = []
            for cap, amount in enumerate((low, high)):
                [(_c, _f, _u, bought, kept, _o, _w)] = tape[3 + cap]
                assert kept == 0
                tariff.append([-bought, -bought - amount])
            prices.append(tariff)
        out.append([case, prices, lanes])
    return out
