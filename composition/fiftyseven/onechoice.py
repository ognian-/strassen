"""Test every singleton extension of the signed stock with exact path cuts."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._outstock import board, params, pen, s
from .closing import compile_solver

REQUIRES = ("exits",)


def values(text):
    return [int(row.split()[-1]) for row in text.splitlines()[-630:]]


def menu(original, scale, changes):
    assert scale % 2 == 0
    z = [a * (scale // 2) for a in original]
    for i, b in changes:
        z[i - 1] = b
    return " ".join(map(str, [64, scale, *z])) + "\n"


def tariffs(names):
    overrides = json.loads(Path(__file__).with_name("_newprices.json").read_text())
    for i, x in enumerate(names):
        if str(x) in overrides:
            scale, updates = overrides[str(x)]
        elif i < 28 and x != 99897:
            scale, updates = 2, [[267, 8]]
        else:
            scale, updates = 2, []
        yield x, 68 if i < 28 and x != 99897 else 70, scale, updates


def solve(folder, names):
    physical, trial, mitm = [
        str(compile_solver(folder, label))
        for label in ("_induced", "_bank", "_bankcut")
    ]
    text = board()
    regular = values(text)
    q = str(Path(folder) / "graph")
    catalog, raw, paid = [], [], []
    for x, k, scale, updates in tariffs(names):
        machine = q + "." + str(x)
        catalog.append(
            check_output([physical, str(x), "2000000", q], input=text, text=True)
        )
        raw.append(
            check_output(
                [trial, "trial", machine], input=menu(regular, 2, []), text=True
            )
        )
        paid.append(
            check_output(
                [mitm, str(k), "6500000", machine],
                input=menu(regular, scale, updates),
                text=True,
            )
        )
    return ["".join(w) for w in (catalog, raw, paid)]


def read_prices(raw):
    out = {}
    for line in raw.splitlines():
        tag, *data = line.split()
        t = list(map(int, data))
        if tag == "test":
            x = t[0]
            cut = {}
            out[x] = cut
            cut["strip"] = []
        elif tag == "strip":
            cut["strip"].append(t)
        elif tag == "visited":
            cut["visited"] = t
        else:
            assert tag == "paired"
            cut["matches"] = t
    return out


def detail(names, catalog, raw, paid):
    lines = iter(catalog.splitlines())
    data = []
    first = read_prices(raw)
    prices = read_prices(paid)
    altered = []
    for x, k, scale, updates in tariffs(names):
        flag, *record = next(lines).split()
        total, edges, wrong, done, support = map(int, record)
        assert flag == "graph" and (wrong, done, support) == (0, 1, 1)
        flag, *record = next(lines).split()
        a, n, vertices, m, root = map(int, record)
        assert flag == "core" and x == a and total == n
        cut = prices[x]
        A, B, finished = cut["visited"]
        assert finished and cut["matches"] == [0, 0]
        old = first[x]["strip"][2][-2:]
        if old != [248, 248]:
            altered.append(x)
        assert cut["strip"][0][:3] == [vertices, first[x]["strip"][0][1], m]
        data.append(
            {
                "x": x,
                "half": k,
                "unit": scale,
                "graph": [n, edges, vertices, m, root],
                "previous": old,
                "cut": cut["strip"],
                "sizes": [A, B],
            }
        )
    assert not list(lines)
    P, W, S, _ = params()
    word = json.loads((pen.HERE / "_paid538.json").read_text())
    assert (
        len(word) == 130
        and all(t in S for q in word for t in q[2:])
        and not s.ledger(word)
    )
    assert s.history(*P, word)["terminal"] == s.history(*P, W)["terminal"]
    return {
        "minimum": 65,
        "changed": altered,
        "cases": data,
        "records": sum(sum(a["sizes"]) for a in data),
    }


def run(times, inputs):
    names = get("exits", inputs)["singles"]
    with TemporaryDirectory() as d:
        return detail(names, *solve(d, names))
