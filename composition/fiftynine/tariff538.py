"""Repayment in time and signed corrections on the exact serial graph."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .loops import ledger, o
from .serial import graph

REQUIRES = ("serial",)
HERE = Path(__file__).parent


def setup(folder):
    receipt, tmp = graph(folder)
    D = json.loads((HERE / "_serialfee.json").read_text())
    fee = [D["unit"], *D["terms"]]
    assert fee[0] == 64 and len(fee) == 631 and max(map(abs, fee)) <= 571

    def build(target):
        source = (
            HERE.parent / "fiftyseven" / "_bankcut.cpp"
            if target == "bank"
            else HERE / ("_" + target + ".cpp")
        )
        name = folder / target
        if not name.exists():
            check_output(["g++", "-std=c++20", "-O3", "-o", str(name), str(source)])
        return name

    def check(target, m, *parameters):
        raw = check_output(
            [build(target), *map(str, parameters)],
            text=True,
            input=" ".join(map(str, [m, *fee])) + "\n",
        )
        return [[k, *map(int, v)] for k, *v in (q.split() for q in raw.splitlines())]

    return receipt, tmp, check


def run(times, inputs):
    S, _, (P, _), data = o.jobs()
    cost = [int(z) for z in data.splitlines()[-2].split()]
    assert (
        len(P) == cost[0] == 130
        and not ledger(cost[1:])
        and max(map(abs, cost[1:])) <= 310
    )
    checked = o.s.history(*S, P)
    assert checked["terminal"] == o.s.history(*S, o.s.source()[538])["terminal"]
    out = {"control": [len(P), checked["peak"], checked["debt"]]}
    with TemporaryDirectory() as td:
        folder = Path(td)
        receipt, tmp, check = setup(folder)
        assert receipt == json.loads((inputs / "serial.json").read_text())
        for m in (57, 59):
            tests = check("bank", m, m, 4000000, tmp)
            if m == 57:
                assert tests[-1][0] == "strip" and not tests[-1][4]
            else:
                assert tests[-1] == ["paired", 0, 0]
            out["band" + str(m)] = tests
        arcs = folder / "timed"
        for m in (61, 64):
            tests = check("datedcut", m, tmp, arcs)
            assert tests[-1][0] == "live"
            out["timed" + str(m)] = tests
        for m in (60, 61, 62):
            for rev in range(2 if m == 60 else 1):
                tests = check(
                    "chords", m, arcs, 5000000, 3, *([] if rev else ["reverse"])
                )
                assert tests[-1][:4] == ["search", m, 3, 1]
                out[("direct" if rev else "reverse") + str(m)] = tests
    return out
