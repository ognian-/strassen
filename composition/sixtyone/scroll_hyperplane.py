"""Act on the normalized coefficients of the unique minimum section at degree 51."""

import argparse
import json
from pathlib import Path

from .scroll_descent import UNITS, alpha, chi
from .scroll_field import ETA, K, X, galois
from .scroll_surface import HERE


def run():
    data = json.loads((HERE / "scroll_surface.json").read_text())
    marks = json.loads((HERE / "scroll_normal.json").read_text())["families"]
    dual = [K(*v) for v in data["dual"]]
    powers = json.loads((HERE / "scroll_chart.json").read_text())["power"]
    # Each entry in the array below is b0^2 times the coefficient,
    # after normalizing the coefficient of w to one.
    seen = {}
    out = []
    for i, f in enumerate(marks):
        cfg = data["sections"][i]["coefficients"]
        scale = -K(*cfg["C2"]) * K(*cfg["theta3"]) / K(*f["mark"]) ** 2
        base = [scale * a for a in dual]
        shifts = []
        for j in range(33):
            key = tuple(
                y * X ** ((j * 7 * powers[m][0]) % 33) for m, y in enumerate(base)
            )
            seen[key] = (i, j)
            shifts.append(key)
        stabs = [[] for _ in range(33)]
        for s in UNITS:
            conjugate = [galois(y, s) / (1 if chi(s) else alpha**2) for y in base]
            for k in range(6):
                v = [y * ETA ** ((-2 * k) % 6) for y in conjugate]
                for j, y in enumerate(shifts):
                    if all(
                        v[m] * X ** ((s * j * 7 * powers[m][0]) % 33) == y[m]
                        for m in range(5)
                    ):
                        stabs[j].append((s, k))
        out.append(stabs)
    counts = [[120 // len(set(a) & set(b)) for b in out[1][:3]] for a in out[0][:3]]
    return {
        "size": len(seen),
        "fields": [[120 // len(x) for x in r] for r in out],
        "stabilizers": out,
        "mixed": counts,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
