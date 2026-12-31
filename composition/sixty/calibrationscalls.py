"""Conditional tree scripts at arbitrary call counts under both installation tariffs."""

import argparse
import json
from fractions import Fraction as Q
from math import ceil
from pathlib import Path

from ..fiftynine.rotpair import alphabetic, membership, past


def span(k, V, D):
    low = Q(0)
    high = None
    for j, z in enumerate(V):
        if j == k:
            continue
        slope = V[k][0] - z[0]
        offset = 32 * D * (z[5] - V[k][5])
        if slope == 0 and offset <= 0:
            return None
        if slope > 0:
            t = Q(offset, slope)
            high = t if high is None else min(high, t)
        if slope < 0:
            low = max(low, Q(offset, slope))
    if high is not None and low >= high:
        return None
    h = None if high is None else ceil(high) - 1
    return [str(low), str(high) if high is not None else None, int(low) + 1, h]


def run():
    data = []
    for i, q, row in past(60, "calibrationsrotate"):
        _n, D, _j, _table, _desc, V = row
        spans = [span(k, V, D) for k in range(5)]
        caps = [
            all(v[5] > z[5] or v[0] > z[0] for h, v in enumerate(V) if h != k)
            for k, z in enumerate(V)
        ]
        prior = min(range(5), key=lambda j: V[j][6])
        assert all(V[prior][6] < z[6] for j, z in enumerate(V) if j != prior)
        fee = V[prior][9] - min(z[9] for z in V)
        best = [k for k, z in enumerate(V) if z[9] == V[prior][9] - fee]
        t = spans[prior]
        assert t and t[2] <= 4096 and (t[3] is None or t[3] >= 4096)
        data.append([i, q, prior, best, fee, caps, spans])
    pack = past(57, "calibrations_packets")
    tests = []
    for name, bits, scans in pack["scans"]:
        W = [v * 34 for v in pack["panels"][2]["prior"][: len(bits)]]
        tests.append([name, membership(W, bits, 128)[0], alphabetic(W, bits, 128)[0]])
    assert tests == past(59, "rotpair")["compared"]
    return {"records": data, "compared": tests}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
