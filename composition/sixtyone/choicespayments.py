"""Control the actual final instruction on the first additional release."""

import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from ..sixty.choicesdebt import FILE, o, problem, replay


def tag(w):
    n, a, b, c = w[-1][-1]
    return (n, *sorted((a, b)), c) if n == 2 else (n, *sorted((b, c)), a)


def run():
    roots = past(60, "choicesdebt")["roots"]
    ceilings = [5, 10, 16, 8]
    limits = [400000, 800000]
    data = problem() + "\n"
    for (_, _, h, z, *_), cap in zip(roots, ceilings, strict=True):
        data += " ".join(map(str, [cap, *limits, len(h), len(z), *h, *z])) + "\n"
    with TemporaryDirectory() as d:
        prog = Path(d) / "last"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(prog),
            ]
        )
        cuts = check_output([str(prog)], input=data, text=True).split("-\n")
    assert cuts.pop() == ""
    p, _, (_paid, _), _ = o.jobs()
    price = {(x, y): v for x, y, v in json.loads(FILE.read_text())["price"]}
    rows = []
    for root, block in zip(roots, cuts, strict=True):
        layers = []
        walks = []
        for line in block.splitlines():
            sym, *v = line.split()
            r = list(map(int, v))
            if sym == "b":
                cutoff = r
            elif sym == "l":
                layers.append(r)
            else:
                assert sym == "w"
                walks.append(replay(p, root, r, price))
        walks.sort(key=lambda t: (t[1], len(t[-1]), tag(t)))
        assert len(walks) == len({tag(w) for w in walks})
        rows.append({"root": root[:4], "cut": cutoff, "states": layers, "menus": walks})
    return {"gates": rows, "limits": limits}


if __name__ == "__main__":
    emit(run)
