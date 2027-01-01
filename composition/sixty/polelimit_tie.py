"""Resolve the axial diagonal ties by the surviving projective phase."""

import argparse
import json
from pathlib import Path

from mpmath.ctx_iv import MPIntervalContext

from composition.fiftynine.poles import change, det

from .polelimit import SCALE, SITE, area, chart, double, enclosure
from .polelimit_front import load


def run():
    iv = MPIntervalContext()
    iv.dps = 44
    source = load()
    eps, (P, V, W, F), _, _ = chart(iv, {})
    i = iv.mpc(0, 1)
    eta = 1 + 2 * i

    def cj(z):
        return iv.mpc(z.real, -z.imag)

    def x(row):
        return iv.mpc(*row[1:])

    def psi(z):
        return z.real + z.imag

    report = {}
    board = load("polelimit_front")["bill"]["4"]
    for group in ("one", "together", "two"):
        for event in board[group]["steps"]:
            for name in ("minus", "plus"):
                for branch in event[name]:
                    if len(branch["term"]) == 1:
                        continue
                    a, b = branch["term"]
                    assert a[1] in (4, 13) and b[1] == a[1] + 4 and a[2] == b[2]
                    prefix = event["key"][:4]
                    t = prefix[:3]
                    assert prefix in ("abc-", "def-", "ghi-")
                    marked = [SITE.index(s) for s in t]
                    p, v, w, f = ([z[j] for j in marked] for z in (P, V, W, F))
                    _, d = area(p, v)
                    d2 = sum(det(*change(p, j, z)) for j, z in enumerate(w)) + double(
                        p, f
                    )
                    Z = [x(q) + eps * x(r) for q, r in zip(P, F, strict=True)]
                    U = [(1, z.real, z.imag) for z in Z]
                    line = [U[j] for j in marked]
                    L = 1 if a[1] == 4 else -i
                    ratio = cj(x(p[0])) / x(p[0])
                    q0 = psi(-8 * L * eta * ratio)
                    delta = [
                        psi(-8 * L * eta * (cj(x(r)) - ratio * x(r)) / Z[j])
                        for j, r in zip(marked, f, strict=True)
                    ]
                    price = iv.mpf(0)
                    for h, idx, count in a[2]:
                        slopes = source["choices"]["4" + prefix][h]["slopes"]
                        signs = [
                            (1 if y[2][0] > 0 else -1)
                            for y in slopes
                            if y[1] in (a[1], b[1])
                        ]
                        assert count == 6 and idx in (0, 2) and signs[0] == -signs[1]
                        k = SITE.index(h)
                        q = psi(-8 * L * eta * cj(Z[k]) / Z[k])
                        lift = sum(
                            det(*change(line, j, U[k])) * z for j, z in enumerate(delta)
                        ) / (d + eps * d2)
                        assert abs(lift) < iv.mpf("1e-7")
                        gain = signs[0] * (q0 - q + lift)
                        if idx == 0:
                            price += 5 * gain / 4
                        else:
                            assert L == 1
                            price += (
                                9 * gain / 4
                                - signs[0]
                                * (2 * (cj(eta) - 4 * eta / Z[k]) * cj(Z[k])).imag
                            )
                    assert 0 not in price
                    key = t + "_" + group + "_" + name
                    report[key] = [
                        a[1],
                        b[1],
                        a[1] if price > 0 else b[1],
                        enclosure(price),
                    ]
    assert len(report) == 15
    return {"scale": SCALE, "per_epsilon_squared": report}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
