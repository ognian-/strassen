"""Global rotations versus rotating each singleton independently."""

import json

from ..twentyseven.fibres import run as legacy
from .common import ARCHIVE, get


def run(times, inputs):
    panel = get("fibres")
    assert json.loads(json.dumps(legacy({}, ARCHIVE))) == panel
    controls = get("equality", inputs)["controls"]
    actions = []
    rows = []
    for (w, ok, result), fees, _ in controls:
        assert ok and all(r[3] for r in fees)
        mid = w[1:9]
        orbit = sorted(mid[j:] + mid[:j] for j in range(8))
        rows.append([w[0], sum(mid), w[9], orbit[0], len(set(map(tuple, orbit)))])
        for n in (0, 1):
            for s in (0, 1):
                keys = []
                for m in (2, 3):
                    order = result[f"{m}/{n}"][s][1]
                    keys.append(order[: order.index(10) + 1])
                actions.append(keys)
    assert actions == panel["prefixes"]
    assert len({tuple(t[:3]) for t in rows}) == 1
    assert len({tuple(t[3]) for t in rows}) == 3
    return dict(
        orbits=rows, profiles=panel["profiles"], labels=panel["labels"]["decision"]
    )
