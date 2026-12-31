"""Two additional spiral bands, real annular stocks, and origin-blind witnesses."""

import json
from itertools import combinations
from math import gcd
from time import process_time

import numpy as np

from ..fiftyeight import _horizons_freq as ff
from ..fiftyeight import _horizons_waves as ww
from ..fiftyseven import supply
from ..fiftyseven._annular import table
from ..fiftyseven.horizons_geometry import BASE


def receive():
    old = json.loads((BASE.parent / "campaign58/horizons_integer.json").read_text())[
        "spares"
    ]["blind"]
    V = np.hstack(
        [
            ff.series(ff.integers(np.arange(8) * 8 + x))
            for k, x in ff.schedules(4)
            if k in ("2_4", "3_5")
        ]
    )
    B = ff.restore(V, np.array(old["list"]) - 1)
    assert B.shape == (128, 18)
    good = np.flatnonzero((B != 0).all(1))
    # For each pair, the ratios of the spare row entries must all be distinct.
    rows = []
    for i, j in combinations(good.tolist(), 2):
        u = {
            int(a) * pow(int(b), -1, ff.P) % ff.P
            for a, b in zip(B[i], B[j], strict=True)
        }
        if len(u) == 18:
            rows.append([i + 1, j + 1])
    return {"basis": old["list"], "count": len(rows), "first": rows[:6]}


def stocks():
    ledger = json.loads((BASE / "supply.json").read_text())
    _, W, _, _, pairs = supply.board(7)
    a = W[pairs[:, 0]]
    L = np.column_stack(
        [np.eye(22, dtype=int)[:, -1], *[d["lift"] for d in ledger["diagrams"][:2]]]
    )
    A = abs(a @ L)
    assert A.sum(0).tolist()[1:] == [665, 680]
    direct = [
        i
        for i, v in table()[0].items()
        if abs(v[-1]) == 1 and all(gcd(21, int(w)) == 1 for w in (v @ L)[1:])
    ]
    need = np.column_stack([A, A.max(1), A.sum(1)])
    need += 3 * (need > 0)
    out = {}
    for x in (9728, 10752):
        for c in (1, 2):
            cells = supply.counts(x, c)
            for s, (p, _) in cells.items():
                margin = p[:, None] - need
                out[f"{x}/{c}/{s}"] = [
                    margin.min(0).tolist(),
                    margin.argmin(0).tolist(),
                ]
                if c == 1 and s == 7:
                    use = next((k for k in (4, 3, 1) if margin[:, k].min() >= 0), None)
                    if use is not None:
                        chosen = supply.labels(x, c, s, need[:, use])
                        supply.check_labels(x, c, s, chosen, need[:, use])
                        out[f"{x}/{c}/{s}"].extend([use, chosen])
    return {"insured": need.sum(0).tolist(), "direct": direct, "supply": out}


def run(times, inputs):
    result = {}
    for name, p in (("receive", receive), ("stocks", stocks)):
        t = process_time()
        result[name] = p()
        times[name] = process_time() - t
    key = json.loads((BASE / "wavekey.json").read_text())
    for i, j in ((9672, 5632), (10572, 6400)):
        t = process_time()
        result[str(i)] = ww.band(i, key, j)
        times[str(i)] = process_time() - t
    return result
