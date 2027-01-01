"""Trace on the actual scroll from a three-open cover, including all 20 test classes."""

import argparse
import json
from pathlib import Path

from .scroll_field import ONE, ZERO, K
from .scroll_forms import P, det3
from .scroll_surface import HERE, setup


def degrees(n):
    return [(i, j) for j in range(n - 1) for i in range(2 * n - 2 - j)]


def jac(g):
    return det3(g, [a.partial(0) for a in g], [a.partial(1) for a in g])


def reducer(tests):
    space = degrees(6)
    assert len(space) == 40
    pivots = {}

    def reduce(poly):
        assert poly.data.keys() <= set(space)
        while poly:
            i = max(poly.data)
            if i not in pivots:
                break
            poly = poly - pivots[i] * poly.data[i]
        return poly

    for i, j in degrees(4):
        for trial in tests:
            y = reduce(trial * P({(i, j): ONE}))
            if y:
                k = max(y.data)
                pivots[k] = y * (1 / y.data[k])
    assert len(pivots) == 39
    (free,) = set(space) - set(pivots)

    def rem(poly):
        x = ZERO
        for i in sorted(space, reverse=True):
            if i in poly.data:
                if i == free:
                    x = poly.data[i]
                else:
                    poly = poly - pivots[i] * poly.data[i]
        assert poly.data.keys() <= {free}
        return x

    J = rem(jac(tests))
    assert J
    inv = 1 / J
    return free, J, lambda f: rem(f) * inv


def computation(sign):
    Z = setup(sign)
    d, h, k, w, c, r, s, U = [
        Z[i] for i in ("d", "h", "k", "omega", "c", "r", "s", "C2")
    ]
    O = P({(0, 0): ONE})
    t = P({(1, 0): ONE})
    z = P({(0, 1): ONE})
    x, a, A, b, B = t, z - t**2 * h, t * z - O * d, O, t**2
    forms = [
        A**2 - b**2 * (3 * d * d) + x * B * k,
        a**2 - B**2 * (3 * h * h) + x * b * k,
        t * t * (3 * w),
    ]
    free, J, trace = reducer(forms)
    volume = jac([x, a, A])
    assert volume == -(t**3 * h + t * z + O * d)
    # Pairs store the even and odd parts for C^2=U, ignoring one factor theta on w.
    rows = [
        (
            x * (row[0] / c) + b * (row[3] / r) + B * (row[4] / s),
            a * row[1] + A * row[2],
        )
        for row in Z["M"]
    ]
    rows.append((x * (1 / c), P({})))
    data = json.loads((HERE / "scroll_surface.json").read_text())
    scalar = -6 * K(*data["determinant"]) / (r * s * c * c * U * U)
    values = {}
    for t, _, L in json.loads((HERE / "scroll_chart.json").read_text())["weights"]:
        indices = [i for i, h in enumerate(L) if h == 2]
        if len(indices) != 3:
            continue
        X, Y = O, P({})
        for i in indices:
            e, f = rows[i]
            X, Y = X * e + Y * f * U, X * f + Y * e
        assert not trace(X * volume)
        value = trace(Y * volume) * scalar
        assert value
        values[t] = [indices, value]
    assert len(values) == 20
    return {"free": free, "jacobian": J, "scalar": scalar, "coefficients": values}


def run():
    return [computation(1), computation(-1)]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(
        json.dumps(run(), default=K.packet, separators=(",", ":")) + "\n"
    )
