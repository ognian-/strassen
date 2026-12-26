"""Assign the excess of each physical triple to its exact decision times."""

import numpy as np

from ._reassoc import examples, replay
from .common import old


def describe(rows):
    a = np.asarray([r[:12] for r in rows])
    j = a[:, 1].astype(bool)
    assert np.array_equal(a[:, 6], [r[4] for r in old("smooth")["rows"][: len(a)]])
    orig = old("focus")["groups"][:2]
    control = [sum(s[3][k] for s in orig) for k in ("success", "edges", "regret")]
    assert control == [j.sum(), a[:, 2].sum(), (a[j, 9] - a[j, 6]).sum()]
    b = a[j]
    index = np.flatnonzero(j)
    w = np.asarray([r[12:] for r in rows if r[1]])
    x = w[:, :336].reshape(-1, 48, 7)
    delta = x[:, :, 4:]
    assert np.all(delta >= 0)
    assert np.array_equal(delta.sum(1), b[:, 9:] - b[:, 6:9])
    drops = np.diff(x[:, :, 1], axis=1) < 0
    assert not np.any(delta[:, :-1][drops])
    loss = delta.sum(0)
    first = int(loss[1:, 0].argmax()) + 1
    assert first == 18
    lead = x[:, first]
    pairs = []
    for i, k in sorted(set(map(tuple, lead[:, [0, 3]]))):
        D = lead[(lead[:, 0] == i) & (lead[:, 3] == k), 4:]
        pairs.append([int(i), int(k), len(D), D.sum(0).tolist(), D.max(0).tolist()])
    q = w[:, 336:].reshape(-1, 2, 6, 7)
    assert (np.diff(q[:, :, :, 0], axis=2) <= 0).all()
    trials = []
    for cn, cut in enumerate((1, first)):
        for rn in range(6):
            v = q[:, cn, rn]
            regret = v[:, :3] - b[:, 6:9]
            assert (regret >= delta[:, :cut].sum(1)).all()
            assert (v[:, 0] <= b[:, 9]).all()
            trials.append(
                {
                    "frozen": cut,
                    "radius": rn + 1,
                    "total": v.sum(0).tolist(),
                    "peak": v.max(0).tolist(),
                    "loss": regret.sum(0).tolist(),
                    "worst": regret.max(0).tolist(),
                    "wins": (v[:, :3] < b[:, 9:]).sum(0).tolist(),
                    "losses": (v[:, :3] > b[:, 9:]).sum(0).tolist(),
                }
            )
    k = int(lead[:, 4].argmax())
    return {
        "control": control,
        "all_totals": a[:, 1:6].sum(0).tolist(),
        "completed": b[:, 2:].sum(0).tolist(),
        "by_time": loss.tolist(),
        "peak": delta.max(0).tolist(),
        "positive": (delta > 0).sum(0).tolist(),
        "raw_costs": x[:, :, 2].sum(0).tolist(),
        "max_costs": x[:, :, 2].max(0).tolist(),
        "first": first,
        "choices": pairs,
        "example": [int(index[k]), b[k].tolist(), x[k].tolist()],
        "trials": trials,
    }


def run(times, inputs):
    return describe(replay("later", examples()))
