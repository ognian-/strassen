"""Absolute identification of the two actual cycles and their transfer-normalized Gram."""

import argparse
import json
from pathlib import Path

from .scroll_basis import G
from .scroll_field import ETA, K, X, galois
from .scroll_surface import HERE, setup

W = K(
    [
        -80,
        86,
        44,
        -127,
        116,
        127,
        -91,
        46,
        84,
        -60,
        30,
        -88,
        -47,
        112,
        -122,
        -62,
        155,
        10,
        -61,
        126,
    ],
    9,
)
TR = -G * (2 * ETA - 1)
R = 6 - TR
B6 = 11 * (3 * R / TR) ** 3


def ram(i):
    return (2 if not i % 3 else -1) * (10 if not i % 11 else -1)


def trace(c):
    v = sum(ram(i) * x for i, x in enumerate(c.n))
    assert not v % c.d
    return v // c.d


def normalize(j, record):
    p = setup(1 - 2 * j)
    R0 = W if not j else W * (5 - G) / 6
    U = p["C2"]
    Q = p["theta3"]
    assert TR**2 == 33 and R * (6 + TR) == 3
    assert R0**6 * B6 == U**3 * Q**2
    q = {int(t): K(*k) for t, (_, k) in record["coefficients"].items()}
    assert len(q) == 20 and all(t % 3 and t % 11 for t in q)
    V = U * Q

    def sigma(t):
        m = q[33 - t]
        sq = t % 11 in [1, 3, 4, 5, 9]
        if t % 3 == 1:
            return -6 * R0 * m / ((6 + TR) if sq else 1)
        return 2 * (V / R0) * m / (R if sq else 1)

    u = sigma(1)
    assert all(galois(u, t) == sigma(t) for t in q)
    z = -4 * 33 * V * q[1] * q[32]
    assert all(galois(z, t) == -4 * 33 * V * k * q[33 - t] for t, k in q.items())
    gram = [trace(z * X**k) for k in range(33)]
    assert gram[0] == 4 and gram[:0:-1] == gram[1:]
    return {"mark": R0, "u": u, "recipe": 1 / u, "gram_scalar": z, "gram": gram}


def run():
    data = json.loads((HERE / "scroll_period.json").read_text())
    out = [normalize(j, t) for j, t in enumerate(data)]
    a, b = out
    common = a["gram_scalar"] * galois(b["u"] / a["u"], 32)
    return {
        "families": out,
        "cross": [trace(common * X**k) for k in range(33)],
        "second_in_first": b["u"] / a["u"],
        "rotate_in_first": galois(a["u"], 16) / a["u"],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(
        json.dumps(run(), default=K.packet, separators=(",", ":")) + "\n"
    )
