"""Rational endpoint bounds using the full nine-dimensional quadratic form."""

import argparse
import json
from pathlib import Path

import sympy as sp

from . import turnprice as base

Q = sp.Rational
LO = Q("0.000707106824041502651765738")
HI = Q("0.000707106824041502651765760")
E = Q(1, 10**6)
W = Q("0.000000125000001364749393914")
NU = Q("0.000000235294129915074929714")
LOW_H = Q("4.54545464274301099e-14")
LOW_F = Q("8.33333351169545886e-14")
A = Q("-0.00000047058828635841326648947328957")
B = Q("-0.00000047058825070778582933958990341")
BETA = Q("0.0006963106659458703579700")


def upper():
    t = HI**2
    assert 0 < LOW_H < LOW_F < t < E
    assert W > 0 and abs(NU - t / 2) < HI
    g = sp.diag(1, 1, 6, 11, 5, Q(1, 4), Q(1, 4), Q(1, 2), Q(1, 2))
    g[3, 5] = g[5, 3] = Q(1, 2)
    g[4, 6] = g[6, 4] = -Q(1, 2)
    y, k, j = 8 * W * t, 2 * W * (1 - t / 4 + NU), 4 * W * NU
    ell = sp.diag(t, t, y, y, 0, 1, 1, k, k)
    ell[2, 7] = ell[7, 2] = ell[3, 8] = ell[8, 3] = j
    counts = []
    for l in (LOW_H, LOW_F, t):
        m = (ell - l * g)[2:, 2:]
        # Successive symmetric eliminations. P and Q excluded at equality.
        neg = 0
        while m.rows:
            assert m[0, 0] != 0
            neg += int(bool(m[0, 0] < 0))
            m = m[1:, 1:] - m[1:, 0] * m[0, 1:] / m[0, 0]
        counts.append(neg)
    assert counts == [1, 2, 3], counts
    gap = LOW_H + LOW_F + 2 * t - (1 + 2 * W) * E
    assert gap > 0, gap
    return counts


def plane():
    n = sp.Matrix(base.frames(5, sp.sympify, sp.sqrt))
    n[:, 5] = sp.Matrix([0, B / 2, BETA / 4, -BETA / 4, A / 2])
    n[:, 10] = sp.Matrix([0, B / 2, BETA / 4, -BETA / 4, -A / 2])
    return n


def lower():
    n = plane()
    assert (sp.Matrix(base.OLD) * n.T).is_zero_matrix
    m = sp.Matrix(base.frames(5, sp.sympify, sp.sqrt))
    diff = max(sum(map(abs, r)) for r in (n - m).tolist())
    s = Q(1, 1000)
    assert 16 * s**2 + diff * (1 + s) ** 2 < Q(1, 2500)
    assert 16 * (2 * s + s**2) < Q(33, 1000)
    w = sp.Matrix(base.responses(0))
    p = n.T * (n * n.T).inv() * n
    for t in (0, LO):
        r = sp.Matrix(base.responses(1)) + (t - 1) * w
        z = (r * p * r.T).diagonal()
        assert max(z) < E, float(max(z) - E)
    # Reuse the initial rational Jacobian right inverses and an enlarged box.
    base.tilt()
    m0 = sp.Matrix(
        list(base.OLD) + [base.g.apply(x, y) for x, y in base.dyads()] + m.tolist()
    )
    for i in range(12):
        v = m0.copy()
        v.row_del(i)
        inv = v.inv()
        rho = Q(33, 1000) * max(sum(map(abs, r)) for r in inv.tolist())
        assert rho < 1
        for t in (0, LO):
            r = sp.Matrix(base.responses(1)) + (t - 1) * w
            assert max(sum(map(abs, row)) for row in (r * inv).tolist()) < 100 * (
                1 - rho
            )
    return 12


def run():
    assert 0 < HI - LO < Q(23, 10**27)
    return {
        "lower": str(LO),
        "upper": str(HI),
        "width": str(HI - LO),
        "inertia": upper(),
        "single_loss_bases": lower(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
