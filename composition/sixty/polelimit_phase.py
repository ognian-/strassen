"""Common and site-specific robust phase libraries on the nine-site chart."""

import argparse
import json
from math import ceil, floor
from pathlib import Path

from mpmath.ctx_iv import MPIntervalContext

from .polelimit import SCALE, SITE
from .polelimit_front import load

UNIT = 10**8


def box(x):
    l = floor(float(x.a) * UNIT) - 1
    r = ceil(float(x.b) * UNIT) + 1
    assert l < x * UNIT < r
    return (l, r)


def K(t):
    return (1 + t * t) / (2 * abs(t * (1 - t)))


def V(t):
    return (1 - t) / (1 + t)


def cost(t):
    k = K(t)
    return k, k * (1 + max(abs(2 * t), abs(1 - t * t)) / (1 + t * t))


def normals(unit, u, w):
    out = [(unit, unit), (unit, u), (V(u), unit)]
    if w is not None:
        out.extend(
            [
                (unit, w),
                (V(w), unit),
                ((unit - u * w) / (unit + u * w), (u + w) / (unit + u * w)),
            ]
        )
    return out


def language(iv):
    data = load()

    def f(x):
        return iv.mpf(x) / SCALE

    geom = {}
    expressions = {}
    g = {h: [tuple(map(f, q)) for q in z] for h, z in data["targets"].items()}
    for line, shape in data["lines"].items():
        geom[line] = {h: abs(f(x)) for h, x in shape["alpha"].items()}
        weights = dict(zip(line, map(f, shape["beta"]), strict=True))
        for contact in line:
            terms = []
            for j in range(18):
                a = sum(weights[h] * sum(g[h][j]) for h in line if h != contact)
                b, c = g[contact][j]
                terms.append((a, weights[contact] * b, weights[contact] * c))
            expressions[line + contact] = terms
    return geom, expressions


def data(iv, geom, expressions):
    # The e and f cofactor obstructions on def and the undamaged diagonal on bdi.
    base = geom["def"]["c"]
    a, _, b = expressions["defe"][13]
    c, _, d = expressions["deff"][13]
    a, b, c, d = (base * x for x in (a, b, c, -d))
    ref = abs(sum(expressions["bdib"][8]))
    e = geom["bdi"]["e"] * ref
    f = geom["bdi"]["f"] * ref
    q = 1 + iv.sqrt(2)
    k = 1 / q
    h = q - 2 * a / b
    m = b * q - a
    one = e * q
    assert 143 < abs(sum(expressions["defe"][4])) * base < 144
    assert 108 < m * k < 109 and 80 < one < 81 and 1 < h < 2
    i = iv.mpf(143) / 100
    j = iv.mpf(132) / 100
    assert (a + b * i) * k > one and e * K(i) > one
    assert 2 * (a + b * j) * k > 150 and e * K(j) * (1 + 1 / iv.sqrt(2)) > 150
    assert 2 * k * (c + d * q) > 150 and q * f > 150

    def balance(x):
        return one + f * K(x) - 2 * k * (c - d * V(x))

    x = iv.mpf(["2.545792427", "2.545792429"])
    assert balance(x.a) > 0 and balance(x.b) < 0
    two = one + f * K(x)
    assert 149 < two < 150
    return {
        "A": a,
        "B": b,
        "C": c,
        "D": d,
        "E": e,
        "F": f,
        "q": q,
        "H": h,
        "J": V(h),
        "M": m,
        "U": k * m,
        "sharp": k * (a + b * q),
        "root": x,
        "angle_degrees": -360 * iv.atan2(V(h), 1) / iv.pi,
        "one": one,
        "same": one * (1 + 1 / iv.sqrt(2)),
        "two": two,
    }


def activated(items):
    items = list(items)
    lo = max(x.a for x, _ in items)
    hits = [k for x, k in items if x.b >= lo]
    return (lo, max(x.b for x, _ in items)), hits


def evaluate(iv, geom, expressions, S, T):
    choices = {h: normals(iv.mpf(1), S[h], T[h]) for h in SITE}
    pressure = {h: cost(u) for h, u in S.items()}
    bills = [[], [], []]
    for line, coords in geom.items():
        local = {h: x * pressure[h][0] for h, x in coords.items()}
        mult = [
            activated((x, h) for h, x in local.items()),
            activated((x * pressure[h][1], h) for h, x in coords.items()),
        ]
        cross = activated(
            (x + y, h + j) for h, x in local.items() for j, y in local.items() if h < j
        )
        mult.append(activated((iv.mpf(z), h) for z, v in (mult[1], cross) for h in v))
        for hit in line:
            peak, traces = activated(
                (abs(a + b * r + c * s), [i, j])
                for i, (r, s) in enumerate(choices[hit])
                for j, (a, b, c) in enumerate(expressions[line + hit])
            )
            for panel, (bound, recipients) in zip(bills, mult, strict=True):
                panel.append(
                    (iv.mpf(bound) * iv.mpf(peak), [line, hit, recipients, traces])
                )
    out = []
    for group in bills:
        peak, winners = activated(group)
        out.append([box(iv.mpf(peak)), winners])
    return out


def run():
    iv = MPIntervalContext()
    iv.dps = 34
    geom, expr = language(iv)
    coeff = data(iv, geom, expr)
    q, h, j = (coeff[x] for x in ("q", "H", "J"))
    grid = normals(iv.mpf(1), -q, -1 / q)
    ancillary = activated(
        (alpha * abs(a + b * r + c * s), [line, hit, recipient, index, col])
        for line, cofactors in geom.items()
        for hit in line
        for recipient, alpha in cofactors.items()
        for index in (3, 5)
        for r, s in (grid[index],)
        for col, (a, b, c) in enumerate(expr[line + hit])
    )
    assert ancillary[0][1] < coeff["M"]
    per = {}
    for name, u, w in [
        ("prior_1", iv.mpf(2), None),
        ("prior_2", iv.mpf(2), iv.mpf(-2)),
        ("bisector", -q, None),
        ("edge_right", -q, h),
        ("edge_left", -q, j),
        ("orthogonal_grid", -q, -1 / q),
        ("mirror_grid", -q, q),
        ("rational", -iv.mpf(12) / 5, -iv.mpf(1) / 4),
    ]:
        per[name] = evaluate(
            iv, geom, expr, dict.fromkeys(SITE, u), dict.fromkeys(SITE, w)
        )
    first = dict.fromkeys(SITE, -q)
    first.update(d=1 / q, e=1 / q, f=coeff["root"])
    second = dict.fromkeys(SITE, iv.mpf(-2))
    t = iv.mpf(1) / 4
    second.update(d=t, e=t, f=t)
    per["individual"] = evaluate(iv, geom, expr, first, second)
    return {
        "scale": UNIT,
        "grid_03_23": [box(iv.mpf(ancillary[0])), ancillary[1]],
        "coefficients": {k: box(x) for k, x in coeff.items()},
        "prices": per,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
