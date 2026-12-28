"""Simultaneous physical bin replacements and a coefficient penalty."""

import json
from math import comb, isqrt, prod
from time import perf_counter

import numpy as np

from ..fiftyfive import _oddminor as om
from ..fiftyfive import diagonalorders as old
from ..fiftyfour import _addresses as ad
from ..lv_pilot import diagonals as dl
from ._twominor import PRIOR, proof


def required(d, q, sizes, minor):
    # Number of nonconstant eigenvalues on the orthogonal complement.
    n = q - len(sizes)
    assert n > 0

    def possible(x):
        return prod(sizes) * (n + q * x) ** n >= minor**2 * n**n

    x = 1
    while not possible(x):
        x *= 2
    y = 0
    while x - y > 1:
        z = (x + y) // 2
        if possible(z):
            x = z
        else:
            y = z
    return {"norm_squared": x, "maximum_entry": isqrt((x - 1) // d) + 1}


def groups(forms, p):
    sizes = []
    for j, (intercepts, rows) in enumerate(forms[: 2 + (p == 8)]):
        tags = (
            np.minimum(intercepts % 4, (-intercepts) % 4)
            if j == 0
            else intercepts % 2
            if j == 1
            else np.zeros_like(intercepts)
        )
        for key in np.unique(tags):
            part = rows[tags == key]
            assert not np.any(part.sum(axis=0))
            sizes.append(len(part))
    return sizes


def run(times, inputs):
    result = {}
    prior = json.loads((PRIOR / "diagonalorders.json").read_text())
    for p in (6, 7, 8):
        t = perf_counter()
        _, H, m = ad.panel(p)
        starts = dl.representatives(p)
        records = {}
        for raw in (False, True):
            forms = list(old.measured(p, starts, H, m, raw))
            sizes = groups(forms, p)
            W = np.vstack([u for _, u in forms[: 2 + (p == 8)]])
            assert len(W) == sum(sizes)
            k = om.binary(W)[0]
            assert len(k) == comb(2 * p, p) // (p + 1)
            rec = {"families": old.table(p, forms), "sum_sizes": sizes}
            if not raw:
                V = sorted(set(range(len(W))) - set(k))
                data = prior[str(p)]
                if p == 8:
                    data = data["plus_twice"]
                det = data["minors" if p == 8 else "diagonal_certificate"]["det_abs"]
                w = data["added_row"]
                rec.update(proof(W[k], W[V], W[w], det))
                rec["minimum_price"] = required(len(k), len(V), sizes, det)
                rec["append_bin"] = w
                rec["cheapest_drop_bin"] = k[rec["append_min"][0]]
                rec["omitted"] = V
            records["raw" if raw else "physical"] = rec
        result[str(p)] = records
        times[str(p)] = perf_counter() - t
    return result
