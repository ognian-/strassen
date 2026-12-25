"""Finite complex samples for the Collatz scope assessment, never an escape test."""

import cmath
import json
from collections import Counter
from fractions import Fraction as Q
from math import isfinite, pi

WINDOWS = {"cycle": (Q(3, 2), Q(3, 4)), "half": (Q(1, 2), Q(1, 4))}
MAPS = ("F", "Fc", "G0", "G2")
LIMITS = (12, 48)


def image(z, name, ctx=None):
    """G labels give the derivative at 1/2. Fc has c=2/pi."""
    p = pi if ctx is None else ctx.pi
    fn = cmath if ctx is None else ctx
    base = z + 0.25 - (z / 2 + 0.25) * fn.cos(p * z)
    if name == "F":
        return base
    sine = fn.sin(p * z)
    if name == "Fc":
        return base + 2 * sine / p
    b = (1 if name == "G2" else -1) - p / 2
    return base + sine**2 * (-0.25 + b * (z - 0.5))


def status(track):
    """Require the final three positions to follow the same named itinerary."""
    for name, targets in (
        ("cycle", (1, 2, 1)),
        ("cycle", (2, 1, 2)),
        ("half", (0.5,) * 3),
        ("zero", (0,) * 3),
    ):
        if all(abs(z - t) < 1 / 64 for z, t in zip(track[-3:], targets, strict=True)):
            return name
    return "unresolved"


def trace(z, name, ctx=None):
    track = [z]
    out = []
    for i in range(1, LIMITS[-1] + 1):
        try:
            z = image(z, name, ctx)
            code = "overflow" if not isfinite(abs(z)) else "exit" if abs(z) > 16 else ""
        except OverflowError:
            code = "overflow"
        if code:
            return tuple(out + [code] * (len(LIMITS) - len(out)))
        track.append(z)
        if i in LIMITS:
            out.append(status(track))
    return tuple(out)


def point(window, width, i, j):
    center, r = WINDOWS[window]
    return center + r * (2 * i - width) / width, r * (width // 2 - 2 * j) / width


def precise(window, width, i, j, name, digits):
    import mpmath as mp

    x, y = point(window, width, i, j)
    with mp.workdps(digits):
        z = mp.mpc(
            mp.mpf(x.numerator) / x.denominator, mp.mpf(y.numerator) / y.denominator
        )
        return trace(z, name, mp)


def panel():
    out = []
    for window in WINDOWS:
        for name in MAPS:
            for width in (120, 240):
                rows = []
                counts = [Counter(), Counter()]
                sensitive = []
                for j in range(width // 2 + 1):
                    row = []
                    for i in range(width + 1):
                        z = complex(*point(window, width, i, j))
                        result = trace(z, name)
                        for ct, label in zip(counts, result, strict=True):
                            ct[label] += 1
                        if (
                            result[0] != result[1]
                            or (row and row[-1] != result)
                            or (rows and rows[-1][i] != result)
                        ):
                            sensitive.append((i, j))
                        row.append(result)
                    rows.append(row)
                if width == 120:
                    coarse = rows
                    continue
                equal = sum(
                    rows[2 * j][2 * i] == v
                    for j, row in enumerate(coarse)
                    for i, v in enumerate(row)
                )
                assert equal == 121 * 61
                chosen = sensitive[:: max(1, len(sensitive) // 24)][:24]
                chosen += [(i, 60) for i in range(0, width + 1, 20)]
                mismatch = []
                for i, j in sorted(set(chosen)):
                    a = precise(window, width, i, j, name, 60)
                    b = precise(window, width, i, j, name, 110)
                    if a != b or a != rows[j][i]:
                        mismatch.append([i, j, rows[j][i], a, b])
                out.append(
                    {
                        "map": name,
                        "window": window,
                        "grid": [241, 121],
                        "matched_coarse": equal,
                        "counts": counts,
                        "coarse_counts": [
                            Counter(z[t] for row in coarse for z in row) for t in (0, 1)
                        ],
                        "rechecked": len(set(chosen)),
                        "mismatch": mismatch,
                    }
                )
    return {"iterations": LIMITS, "cutoff": 16, "radius": "1/64", "rows": out}


if __name__ == "__main__":
    print(json.dumps(panel(), indent=2))
