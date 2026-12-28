"""A meet in full signed ledgers at the middle auxiliary operation."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive import pricecut as old
from ..fiftyfour import _signed as s
from ..fortyseven.common import past

HERE = Path(__file__).parent


def instance():
    entry = past(54, "stock")["inputs"]
    params = s.from_inputs(entry, 538)
    raw = json.loads(s.FILE.read_text())
    old_ops = [s.decode(raw["pairs"], *t) for t in raw["subsequences"]["538"]]
    return entry, params, old_ops


def signed(params, dictionary):
    live, protected, fixed = params
    base = s.source()[538]
    prices = json.loads(old.FILE.read_text())["limited1"]
    tariff = {(a, b): v for a, b, v in prices}
    assert set(tariff) <= {(a, b) for a, b, _ in dictionary}
    rows = [
        [len(live), *live],
        [len(protected), *protected],
        [1, *base[0][2:]],
        *fixed,
        *s.F,
        s.history(*params, base)["terminal"],
        *([a, b, tariff.get((a, b), 0)] for a, b, _ in sorted(dictionary)),
    ]
    text = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    with TemporaryDirectory() as tmp:
        exe = str(Path(tmp) / "ledgercut")
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(HERE / "_ledgercut.cpp"),
                "-o",
                exe,
            ]
        )
        lines = check_output([exe], input=text, text=True).splitlines()
    graph, left, right, matches = [list(map(int, row.split())) for row in lines]
    assert len(left) == len(right) == 65 and matches[-1] == 0
    return {"graph": graph, "prefix": left, "suffix": right, "meet": matches}


def run(times, inputs):
    entry, params, old_ops = instance()
    vocab = old.dictionary(old_ops)
    assert len(vocab) == 310
    route = json.loads((HERE / "_paid538.json").read_text())
    assert old.labels(route) <= vocab
    assert len(route) == 130 and not s.ledger(route)
    assert (
        s.history(*params, route)["terminal"] == s.history(*params, old_ops)["terminal"]
    )
    return {
        "certificate": signed(params, vocab),
        "replay": old.certify_all(entry, {"middle": route}),
        "additional": sorted(old.labels(route) - old.labels(old_ops)),
        "terms": len({x for t in route for x in t[2:]}),
        "minimum": 65,
    }
