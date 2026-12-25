"""First strictly larger depths with no repeated pair on a path."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._askdates import build, prepare, price


def run(times, inputs):
    V = next(V for shape, R, V in get("reassign", inputs) if shape == [4, 2, 2])
    rows = []
    with TemporaryDirectory() as d:
        path = Path(d) / "ask"
        build(path)
        for tag in ("timingwords", "quotedates"):
            for kind, A, B, Q in get(tag, inputs):
                if Q[-1][1] is not None:
                    continue
                a, _b, G = prepare(V, (0, 1), kind)
                assert [
                    list(t) if kind == "bill" else [list(s) for s in t] for t in a
                ] == A
                h = Q[-1][0][-1][0]
                rows.append([kind, price(path, G, len(a), 1, True, h + 1, h + 1)])
    return rows
