"""Lower bill when the u decision is frozen, even with both eu prefixes."""

import argparse
import json
from pathlib import Path

from mpmath.ctx_iv import MPIntervalContext

from composition.sixty.walkcellstriple import entropy


def run():
    iv = MPIntervalContext()
    iv.dps = 30
    d = iv.mpf
    h = entropy(iv)
    a, v, p, q, y, l = map(
        d, ("1.1", ".18", ".516643", ".501593", ".157985", "1.436878")
    )
    z = 4 - p - q
    early = (
        h(2 + p + q, z - y, 1 + y) - h(p, 1 - p) - h(q, 2 - q) + h(a, q) - h(y, v - y)
    )
    late = h(a, 2 - a) - 2 * iv.ln(2) + h(v, 1 - v) - h(1, y)
    dp = iv.ln((z - y) * p / ((2 + p + q) * (1 - p)))
    dq = iv.ln((z - y) * (a + q) / ((2 + p + q) * (2 - q)))
    dy = iv.ln((z - y) * y / ((1 + y) * (v - y))) - l * iv.ln((1 + y) / y)
    dr = iv.ln((1 + y) * (z - y - 1 + q / 2) / (z - y)) + l * iv.ln(1 + y)
    error = abs(dp) + 2 * abs(dq) + v * abs(dy)
    assert dr > d(".049") and error < d(".00001")
    base = early + l * late - error
    assert iv.exp(base / 7) > d("2.4581")
    shift = d(".0015")
    eta = h(shift, 7 - shift) + shift * iv.ln(5)
    assert iv.exp((base - eta - d("1e-14")) / 7) > d("2.452")
    eps = d("1e-9")
    assert h(1 - eps, eps) - h(1 - 2 * eps, eps) > d("9e-19")
    assert h(2 * eps, 7 - 2 * eps) + 2 * eps * iv.ln(5) < d("6e-8")
    shift0 = d("1e-24")
    assert 4 * (h(shift0, 7 - shift0) + shift0 * iv.ln(10000)) < d("1e-20")
    return {
        "a": 1100000,
        "v": 180000,
        "tangent": [516643, 501593, 0, 157985, 1436878],
        "scale": 10**6,
        "lower": [2458100, 2452000],
        "displaced": 1500,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
