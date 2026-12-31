"""Freeze a reversal-even reading and test the remaining signed part on complete rings."""

import argparse
import json
from itertools import product
from math import pi
from pathlib import Path

import numpy as np

from ..fiftyeight import _horizons_waves as ww
from ..fiftyfive.ulamfields import PREFIX, WHEEL
from ..fiftyseven import waveinside as old

KEY = Path("artifacts/campaign57/wavekey.json")
SIGNS = np.array(list(product((-1, 1), repeat=7)))


def stable(block, m, panels):
    """Expand the short symmetric integral to second order. Reduce the long phase once."""
    n = block + np.arange(m + 2) + 0.5
    v = block + np.arange(m + 1, dtype=float) + 1.0
    z = np.log1p((n - block) / block)
    h = np.log1p((v - block) / block)
    p = np.zeros((len(panels), len(n)))
    q = np.zeros((len(panels), len(v)))
    for freq in panels.T:
        w = freq[:, None]
        lng = np.log(np.longdouble(block)) * w.astype(np.longdouble)
        offset = np.arctan2(np.sin(lng), np.cos(lng)).astype(float)
        a = offset + w * z
        p -= (np.cos(a) + 2 * w * np.sin(a)) / (0.25 + w * w)
        b = offset + w * h
        q -= 2 * (
            (1 + (0.75 - w * w) / (24 * v**2)) * np.cos(b)
            + (w / (12 * v**2)) * np.sin(b)
        )
    return p, q / np.sqrt(v)


def rows(y, forecast, n, r):
    arc = (n - r[1]) // r[0] if isinstance(r, tuple) else np.arange(len(n)) // r
    data = np.vstack((y, forecast))
    for mode, cells in (("arc", arc), ("residue", 30 * arc + n % 30)):
        ix = np.argsort(cells, kind="stable")
        groups = cells[ix]
        start = np.r_[0, np.flatnonzero(np.diff(groups)) + 1]
        size = np.diff(np.r_[start, len(ix)])
        x = data[:, ix]
        x -= np.repeat(np.add.reduceat(x, start, axis=1) / size, size, axis=1)
        if mode == "residue":
            t = np.arange(len(ix)) - np.repeat(start + (size - 1) / 2, size)
            back = np.arange(len(ix)) - (2 * t).astype(int)
            assert np.array_equal(groups, groups[back])
        yield mode, x
        if mode == "residue":
            a = np.add.reduceat(x * t, start, axis=1) / np.add.reduceat(t * t, start)
            x = x - t * np.repeat(a, size, axis=1)
            yield "line", x
            u = (x - x[:, back]) / 2
            yield "anti", u
            yield "even", x - u
            # cross products on the surviving part under all legal reversals
            yield "cells", np.add.reduceat(u[0] * u[1:], start, axis=1)


def score(x):
    return np.vstack(
        (np.full(len(x) - 1, x[0] @ x[0]), x[1:] @ x[0], (x[1:] ** 2).sum(axis=1))
    )


def signs(cells, full):
    # Alternative minus comparator with fixed denominators, measured on the full band.
    delta = np.array([full[1, 3], full[1, 3] - full[1, 4], full[1, 3] - full[1, 5]])
    penalty = np.array([full[2, 3], full[2, 3] - full[2, 4], full[2, 3] - full[2, 5]])
    obs = np.vstack(
        (
            cells[:, 3, :].ravel(),
            (cells[:, 3, :] - cells[:, 4, :]).ravel(),
            (cells[:, 3, :] - cells[:, 5, :]).ravel(),
        )
    )
    assert np.allclose(delta, obs.sum(axis=1), rtol=1e-9, atol=2e-16)
    blocks = obs.reshape((3, 7, -1)).sum(axis=2)
    control = SIGNS @ blocks.T
    result = []
    for j in range(3):
        value = control[-1, j]
        gap = (2 * value - penalty[j]) / full[0, 3]
        count = int((control[:, j] >= value).sum())
        top = np.abs(obs[j]).sum()
        result.append(
            {
                "gap": gap,
                "tail": count,
                "adjusted": min(1.0, 12 * count / 128),
                "cross": value,
                "span": [-top, top],
                "variance": obs[j] @ obs[j],
                "rings": blocks[j].tolist(),
            }
        )
    return result


def inherit(r, prime, waves, origin):
    # The two early angular cycles. Everything cancels inside each half and residue.
    assert r % 180 == 0
    j = r // 180
    d = np.array([-90, 60, -60, 90, 0, 180]) * j
    H = np.array([[1, -1, -1, 1, 0, 0], [1, -1, 0, 0, -1, 1]])
    trace = []
    for s in range(4):
        slots = s * 2 * r + r + d - 1
        Y = H @ prime[slots]
        Z = H @ waves[:, slots].T
        if origin == 2:
            assert not Y.any() and not Z.any()
        A = np.linalg.solve(H @ H.T, Z)
        gain = 2 * Y @ A - (Z * A).sum(axis=0)
        trace.append({"signal": Y.tolist(), "gain": gain.tolist(), "waves": Z.tolist()})
    return trace


def band(r0, key, source):
    roots = np.array(
        [
            key[group]["panels"][f]
            for group in ("fixed", str(source))
            for f in ww.PANELS
        ],
        float,
    )
    a, b = r0 - 3, r0 + 3
    first, last = (2 * a - 1) ** 2, (2 * b + 1) ** 2 + 1
    n0, prefix = ww.previous(first)
    p, L = ww.population(first + 1, last)
    n1, right = ww.previous(last)
    psi = prefix + np.cumsum(L, dtype=np.longdouble)
    assert n1 - n0 == int(p.sum()) and abs(psi[-1] - right) < 1e-5
    ledger = {}
    chart = {}
    checks = []
    for r in range(a, b + 1):
        block = (2 * r - 1) ** 2
        m = 8 * r
        wave, steps = stable(block, m, roots)
        if r == r0:
            huge, diff = old.phase(block, m, roots)
            checks = [float(np.max(abs(wave - huge))), float(np.max(abs(steps - diff)))]
        for c in (1, 2):
            s = slice(c - 1, c - 1 + m)
            labels = block + np.arange(m) + c
            x = labels + 0.5
            den = x**0.5
            w = WHEEL[labels % 30]
            marks = p[labels - first - 1]
            y = (
                (psi[labels - first - 1] - x + np.log(2 * pi) + np.log1p(-1 / x**2) / 2)
                / den
            ).astype(float) - PREFIX[labels % 30] / den
            prime = marks * np.log(labels) - w
            f = steps[:, s] * w
            if r == r0:
                chart[c] = inherit(r, prime, f, c)
            if r % 3 == 0:
                perm = old.permute(labels, r, c)[-1]
                triple = old.triples(r, labels, w, steps[:, s], marks, perm)
                ledger.setdefault(f"{c}/triple", []).append(triple)
            for tag, y0, z0, odd in (
                ("prime", prime, f, False),
                ("cumulative", y, wave[:, c : c + m], False),
                ("odd", prime, f, True),
            ):
                if odd:
                    keep = labels % 2 == 1
                    # Use the original addresses to form the arcs, even when r is odd.
                    v = labels[keep]
                    # See odd-specific row geometry in the cell construction below.
                    it = rows(y0[keep], z0[:, keep], v, (r, labels[0]))
                else:
                    it = rows(y0, z0, labels, r)
                for mode, x0 in it:
                    ledger.setdefault(f"{c}/{tag}/{mode}", []).append(
                        x0 if mode == "cells" else score(x0)
                    )
    data = {}
    for name, val in ledger.items():
        total = np.sum(val, axis=0)
        if name.endswith("/cells"):
            data[name] = signs(
                np.array(val), np.sum(ledger[name[:-5] + "anti"], axis=0)
            )
        else:
            den, cross, norm = total[:3]
            data[name] = {
                "gain": ((2 * cross - norm) / den).tolist(),
                "energy": float(den[0]),
                "cross": cross.tolist(),
                "cost": norm.tolist(),
            }
            if name.endswith("triple"):
                data[name]["seeded"] = ((2 * total[-1] - norm) / den).tolist()
    return {
        "radius": r0,
        "source": source,
        "labels": 56 * r0,
        "primes": n1 - n0,
        "closure": float(psi[-1] - right),
        "inherited": chart,
        "baseline_check": checks,
        "scores": data,
    }


def run():
    key = json.loads(KEY.read_text())
    return [
        band(r0, key, source) for r0, source in ((180 * 71, 5632), (180 * 73, 6400))
    ]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(
        json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    )
