"""Oriented four-gap starts and the six remaining 3,4,18 inventories."""

import json
from argparse import ArgumentParser
from itertools import accumulate, combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftynine._jacobitails import controls, critical
from ..fiftyseven.movement import read
from ..fiftysix.tailguard import palettes
from ..sixty.movement_forest import placement
from ..sixty.movement_trials import DRIVER


def compile_source(exe, trial=False):
    cpp = Path(__file__).with_suffix(".cpp")
    if trial:
        src = cpp.read_text().split("int main()")[0] + DRIVER
        cpp = exe.with_suffix(".cpp")
        cpp.write_text(src)
    check_output(["g++", "-std=c++17", "-O3", "-march=native", cpp, "-o", exe])


def part(exe, index):
    d, s = list(palettes(3))[index]
    data = " ".join(map(str, (index, 3, 4, 400000000, *d, *s))) + "\n"
    lines = check_output([exe], text=True, input=data).splitlines()
    rec = list(map(int, lines[-2].split()))
    starts = list(map(int, lines[-1].split()[1:]))
    assert rec[:3] == [index, 3, 4] and rec[3] == rec[5] and rec[-1] + rec[-2] == rec[8]
    found = []
    backlog = []
    for row in lines[:-2]:
        tag, *values = row.split()
        if tag == "w":
            contacts, size, *path = map(int, values)
            assert size == 18 == len(path)
            backlog.append((contacts, path))
        else:
            assert tag == "s"
            short = list(map(int, values))
            for contacts, path in backlog:
                core = [path, short[:3], short[3:]]
                dist = []
                for seq in core:
                    dist.extend(
                        y - x for x, y in combinations(accumulate(seq, initial=0), 2)
                    )
                assert (
                    len(dist) == len(set(dist)) and sum(critical(572, core)) == contacts
                )
                lift = placement(core)
                assert lift.get("forced") or lift.get("verified")
                found.append([core, contacts, lift])
            backlog = []
    assert len(found) == rec[8] and not backlog
    return {"record": rec, "starts": starts, "solutions": found}


def guards(exe):
    probes = read("movement_trials", 60)
    data = "".join(
        " ".join(map(str, (len(w), *w, *s, z))) + "\n" for w, s, z, *_ in probes
    )
    lines = check_output([exe], text=True, input=data).splitlines()
    out = []
    orders = []
    for row in lines:
        tag, *vals = row.split()
        if tag == "w":
            force, m, *order = map(int, vals)
            assert not force and m == len(order)
            orders.append(order)
        else:
            assert tag == "t"
            calls, n = map(int, vals)
            assert n == len(orders) and sorted(orders) == probes[len(out)][-1]
            out.append([calls, n])
            orders = []
    assert len(out) == len(probes) == 24
    return out


def finish(rows):
    assert [r["record"][0] for r in rows] == list(range(6))
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "check"
        compile_source(exe, True)
        trials = guards(exe)
    board = controls()
    assert json.loads(json.dumps(board)) == read("movement_physical", 60)
    return {"palettes": rows, "trials": trials, "placement": board}


def run():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "walk"
        compile_source(exe)
        return finish([part(exe, j) for j in range(6)])


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2, sort_keys=True) + "\n")
