"""Resolve the one-dimensional kernels left by the two-dimensional tests."""

from ..thirtyone.fox import kernel, project
from ..thirtysix import rays
from .fox import covers, old
from .common import get


def run(times, inputs):
    z = get("fox", inputs)["certification"]
    H, cuts, banks = covers()
    planes = [v["plane"] for v in rays.f.get("fox", rays.f.XXV)["planes"]]
    records = []
    ids = {}
    for trio, width, n, _, bad, (_, proved, left) in z["checks"]:
        rows = []
        for S in banks:
            b = old.f.bank() + old.extra(sorted(S | {H[k] for k in trio}))
            if len(b) == width:
                rows.append(b)
        assert len(rows) == n and len(proved) == bad and proved.count(-2) == len(left)
        decoded = []
        for i, cut in left:
            M = [a for j, a in enumerate(rows[i]) if j not in cut]
            d, u = kernel(M)
            assert d == 1
            decoded.append(ids.setdefault(u, len(ids)))
        records.append([trio, width, decoded])
    return dict(records=records, rays=[[u, project(u, planes)] for u in ids])
