"""Static measurement controls and repeat restrictions on counts 3,3,2."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftythree.queries import outcome, solve
from ..fortyseven.common import get
from ._askdates import build, prepare, price


def run(times, inputs):
    V = next(V for shape, R, V in get("reassign", inputs) if shape == [3, 3, 2])
    A, B, G = prepare(V, (0, 1), "pick")
    assert A == B
    D = {x: outcome(R, (0, 1), "pick") for w, x, R in V}
    with TemporaryDirectory() as d:
        path = Path(d) / "ask"
        build(path)
        # Reprove failure at twelve in thirdlie. A positive tree at
        # thirteen supplies the other half without reusing its cache.
        extra = price(path, G, len(A), 1, True, 13, 13)
    return {"once": extra, "fixed": [solve(D, "pick", e) for e in (0, 1)]}
