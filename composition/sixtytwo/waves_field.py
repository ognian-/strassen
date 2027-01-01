"""One physical reflection for two origins on the third prespecified band."""

import json
from pathlib import Path
from types import FunctionType

import numpy as np

from ..sixtyone import waves_field as m
from ._write import emit

R = 180 * 87


def windows(r, c):
    starts = (2 * r - 1) ** 2 + c + np.repeat(np.arange(8) * r, 30)
    first = starts + (np.arange(240) - starts) % 30
    last = starts + r - 1 - (starts + r - 1 - np.arange(240)) % 30
    return np.stack((first, last), axis=1)


def legal(r):
    a, b = windows(r, 1), windows(r, 2)
    same = np.all(a == b, axis=1)
    assert same.sum() == (232 if r == R else 224)
    assert np.all(np.maximum(a[:, 0], b[:, 0]) + 90 < np.minimum(a[:, 1], b[:, 1]))
    assert np.all(a[~same].sum(1) != b[~same].sum(1))
    # Lost and gained labels are the two end cells on every arc.
    return same


def common(tapes, data, name):
    fixed = np.zeros(3)
    span = np.zeros(3)
    dropped = np.zeros(3)
    pairs = []
    keys = [str(c) + "/" + name for c in [1, 2]]
    free0 = sum(np.array(data["reversals"][k]["legal_span"]) for k in keys)
    got = []
    for r in range(R - 5, R + 6):
        a, b = [tapes[k, r] for k in keys]
        raw = a + b
        same = legal(r)
        fixed += raw[:, ~same].sum(1)
        dropped += abs(raw[:, ~same]).sum(1)
        if r == R:
            for i, k in enumerate(keys):
                for v in data["geometry"][k]:
                    u, w = v["cells"]
                    assert same[u] == same[w] == (i == 0)
                    if i == 0:
                        raw[:, u] += raw[:, w]
                        raw[:, w] = 0
                        same[w] = False
                        pairs.append([u, w])
        span += abs(raw[:, same]).sum(1)
        got.append(int(same.sum()))
    assert sum(got) == 2468 and np.all(abs(fixed) <= dropped + 1e-14)
    energy = sum(data["scores"][k + "/signed"]["energy"] for k in keys)
    costs = sum(np.array(data["scores"][k + "/signed"]["charges"]) for k in keys)
    cost = np.asarray([costs[3], costs[3] - costs[8], costs[3] - costs[9]])
    return {
        "degrees": got,
        "links": pairs,
        "constant": fixed.tolist(),
        "gain": [(2 * (fixed + s * span) - cost) / energy for s in (-1, 1)],
        "independent": (2 * free0 - cost) / energy,
    }


def run():
    old = json.loads(Path("artifacts/campaign61/waves_field.json").read_text())
    bad = old["windows"][1]
    assert bad["radius"] == 14940
    loss = [bad["reversals"][f"{c}/prime"]["gaps"] for c in (1, 2)]
    assert all(v[1] < 0 and v[2] < 0 for v in loss)
    tapes = {}

    def bycell(y, waves, labels, r, design, central):
        panel = m.bycell(y, waves, labels, r, design, central)
        c = int(labels[0]) - (2 * r - 1) ** 2
        k = f"{c}/prime" if (f"{c}/prime", r) not in tapes else f"{c}/cumulative"
        assert (k, r) not in tapes
        tapes[k, r] = panel[2]
        return panel

    # Keep the original instrument unchanged, recording its pre-link cross terms.
    measure = FunctionType(m.band.__code__, dict(m.band.__globals__, bycell=bycell))
    data = measure(R, json.loads(m.KEY.read_text()), 6400)
    joint = {}
    for name in ["prime", "cumulative"]:
        out = common(tapes, data, name)
        out["gain"] = [w.tolist() for w in out["gain"]]
        out["independent"] = out["independent"].tolist()
        joint[name] = out
    return {"loss": loss, "columns": m.NAMES, "third": data, "joint": joint}


if __name__ == "__main__":
    emit(run)
