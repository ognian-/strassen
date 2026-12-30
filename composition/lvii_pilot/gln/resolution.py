"""Post-hoc control of the fixed-window inverse at both centres against Lambda = 1."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np

from . import zeta_bands as b


def lam_array(stop):
    """Eratosthenes and exact, disjoint power supports, plain doubles."""
    a = np.zeros(stop, float)
    keep = np.ones(stop, bool)
    keep[:2] = False
    for p in range(2, int(np.sqrt(stop)) + 1):
        if keep[p]:
            keep[p * p :: p] = False
            j = p * p
            while j < stop:
                a[j] = np.log(p)
                j *= p
    a[keep] = np.log(np.flatnonzero(keep))
    return a


def energy(x):
    return np.einsum("...i,...i->...", x, x)


def sums(a, lo, hi, g, block=150000):
    """Each label n corresponds to the second difference at x=n."""
    out = np.zeros((2, 6))
    for j in range(lo, hi, block):
        n = np.arange(j, min(hi, j + block) + 1, dtype=float)
        y = a[j : j + len(n)]
        z = np.stack(list(b.integer_predictions(n, g)))
        for c in (0, 1):
            view = slice(c, len(n) - 1 + c)
            u = y[view]
            out[c] += np.r_[energy(u), energy(u - 1), energy(z[:, view] - u)]
    return out


def run():
    old = b.OLD.with_name("sites.json").read_bytes()
    prior = json.loads(old)
    current = json.loads(
        (
            Path(__file__).resolve().parents[3]
            / "artifacts/campaign57_pilot/gln_zeta_bands.json"
        ).read_bytes()
    )
    assert current["columns"] == prior["columns"]
    g = np.array(b.source(), dtype=float)
    a = lam_array((2 * b.w.BANDS[-1][1] + 1) ** 2 + 2)
    bands = []
    for (lo, hi), row, cur in zip(
        b.w.BANDS, prior["bands"], current["bands"], strict=True
    ):
        assert [lo, hi] == row["radii"] == cur["radii"]
        baseline = row["von_mangoldt"]["site"]
        table = sums(a, (2 * lo - 1) ** 2 + 1, (2 * hi + 1) ** 2 + 1, g)
        report = {"radii": [lo, hi], "lv_site": baseline["score"], "centres": {}}
        np.testing.assert_allclose(table[0, 1], baseline["energy"], rtol=2e-13)
        for k, r in enumerate(table, 1):
            ct = cur["centres"][str(k)]["integer"]
            assert (1 - r[2:] / r[0]).round(7).tolist() == ct["score"]
            report["centres"][str(k)] = {
                "baseline": round(1 - float(r[1] / r[0]), 12),
                "gain": (1 - r[2:] / r[1]).round(12).tolist(),
            }
        bands.append(report)
    return {
        "columns": current["columns"],
        "bands": bands,
        "lv_sites_digest": sha256(old).hexdigest(),
    }
