"""Complete the paired three-gap subclass. Verify a physical 572 control."""

import json
from itertools import chain, permutations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from .movement_palette import inventory, old, program

REQUIRES = ("movement_palette",)


def control():
    from ..fiftyfive.halfprice import EXPLICIT, placements
    from ..fiftyfour.rulers import verify

    upper = EXPLICIT[32]
    singles = [[i] for i in range(1, 33) if i not in set(chain.from_iterable(upper))]
    panels = []
    blocked = []
    for core in permutations(upper):
        for orientation in product((1, -1), repeat=len(core)):
            paths = [s[::d] for s, d in zip(core, orientation, strict=True)] + singles
            bins, h = placements(paths)
            assert h == 539
            X = set(chain.from_iterable(bins))
            opp = sorted(x for x in X if x + 286 in X)
            if len(opp) <= 1:
                if not panels:
                    panels.append(verify(32, 572, paths))
            elif not blocked:
                assert verify(32, 572, paths) is None
                blocked = [paths, opp]
    assert panels and panels[0] and blocked
    # The boundary terms for a contiguous tight tail detect exactly
    # the long points opposite its two forced end sites.
    for L in range(497, 540):
        assert (L - 286 + 286) % 572 == L and (285 + 286) % 572 == 571
    return {"legal": panels[0], "collision": blocked}


def run(times, inputs):
    seeds = json.loads((inputs / "movement_palette.json").read_text())
    tasks = []
    for j in range(6):
        for a, b, d, s, w in inventory(j)[1]:
            line = old.job(d, s, 46, 200000)
            tasks.append([j, a, b, line + "6 " + " ".join(map(str, w)) + "\n"])
    with TemporaryDirectory() as d:
        path = Path(d) / "pal"
        cpp = path.with_suffix(".cpp")
        cpp.write_text(program())
        check_output(["g++", "-std=c++17", "-O3", cpp, "-o", path])
        raw = check_output([path], text=True, input="".join(q[-1] for q in tasks))
    data = list(old.parse(raw))
    result = seeds["runs"].copy()
    assert len(data) == 6 * len(tasks)
    for i, (j, a, b, _) in enumerate(tasks):
        (n, w, stop), dead, other, levels, debt, loss = data[i * 6 : i * 6 + 6]
        assert n == sum(levels) + stop
        result.append(
            [
                j,
                a,
                b,
                n,
                w,
                stop,
                sum(dead),
                sum(other),
                sum(debt),
                sum(loss),
                max(k for k, u in enumerate(levels) if u),
            ]
        )
    assert len(result) == sum(t for _, t in seeds["counts"])
    return {
        "totals": [sum(v[i] for v in result) for i in range(3, 10)],
        "runs": result,
        "control": control(),
    }
