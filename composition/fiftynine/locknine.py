"""If the first nine spares are already committed, can thirteen ever suffice?"""

import json
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._binmenu import compile_cover
from ._binprices import Instrument
from .pairfloor import prepare

REQUIRES = ("fourteen",)


def run(times, inputs):
    panel = json.loads((inputs / "fourteen.json").read_text())
    sp, floor, bits = prepare(Instrument(8))
    assert floor == 10
    ids = [sp.index(k) for k in panel["new"]]
    solution = sum(1 << j for j in ids)
    assert all(w & solution for w in bits)
    out = []
    with TemporaryDirectory() as d:
        path = compile_cover(d)
        for k in (10, 9):
            chosen = sum(1 << j for j in ids[:k])
            left = [w for w in bits if not w & chosen]
            data = [f"{len(sp)} {len(left)} 4"]
            for w in left:
                data.append(
                    " ".join(
                        map(
                            str,
                            [w.bit_count(), *[i for i in range(len(sp)) if w >> i & 1]],
                        )
                    )
                )
            got = check_output([path], text=True, input="\n".join(data) + "\n")
            rows = [list(map(int, t.split())) for t in got.splitlines()]
            assert rows[-1][0] <= 14 - k
            out.append({"locked": k, "remaining": len(left), "binary": rows})
    return out
