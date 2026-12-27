"""Periodic LIV charts with supplied prime labels and complex displacement waves."""

import json
from itertools import product
from math import sqrt

import numpy as np
from sympy import sieve

from ..liv_pilot.bytebook import P
from ..liv_pilot.flows import switches
from .waves import ordinates


def path(signs):
    labels, _, points = switches(signs)
    z = np.array([complex(*q) for q in points])
    return np.array(labels), np.roll(z, -1) - z


def powers(v, labels, gamma):
    phase = np.exp(1j * np.outer(gamma, np.log(labels)))
    return (np.abs(v @ phase.T) / np.abs(v).sum(axis=-1, keepdims=True)) ** 2


def partners(signs):
    return tuple(-s for s in reversed(signs))


def closest(data, pairs, words, precision=12):
    a, b = pairs
    if len(a) == 0:
        return None
    d = np.linalg.norm(data[a] - data[b], axis=1)
    j = d.argmin()
    return {
        "minimum": float(f"{d[j]:.{precision}g}"),
        "words": [words[a[j]], words[b[j]]],
    }


def panel(v, labels, sets, words, pairs, twin):
    norm = np.abs(v).sum(axis=1)
    assert np.all(v.sum(axis=1) == 0) and np.allclose(norm, norm[0])

    def compare(x):
        return {"all": closest(x, pairs, words), "partners": closest(x, twin, words)}

    curve = 2 * (np.abs(v @ np.log(labels)) / norm) ** 2
    rows = {}
    for name, f in sets.items():
        w = powers(v, labels, f)
        assert np.allclose(
            w,
            powers(1j * np.roll(v, 1, axis=1), np.roll(labels * 5, 1), f),
            atol=1e-12,
            rtol=0,
        )
        rows[name] = {
            "joint": compare(w),
            "single": [compare(col[:, None]) for col in w.T],
        }
    return {"curvature": compare(curve[:, None]), "panels": rows}


def catalogue(k, primes, sets):
    signs = list(product((-1, 1), repeat=k))
    lookup = {s: i for i, s in enumerate(signs)}
    words = ["".join("+" if x == 1 else "-" for x in s) for s in signs]
    pairs = np.triu_indices(len(words), 1)
    twin = np.array(
        [
            (i, lookup[partners(s)])
            for i, s in enumerate(signs)
            if i < lookup[partners(s)]
        ],
        dtype=int,
    ).T
    ids = path(signs[0])[0]
    v = np.stack([path(s)[1] for s in signs])
    a, b = twin
    assert np.array_equal(v[b], np.roll(v[a, ::-1].conj(), -1, axis=1))
    assert np.allclose(np.abs(np.fft.fft(v[a])), np.abs(np.fft.fft(v[b])))
    # Shortcut 1,2,1,2 clock at the departure, two copies of the odd period.
    clocks = np.tile([1, 2], v.shape[1])
    for g in sets.values():
        assert powers(np.tile(v, 2), clocks, g).max() < 1e-25
    return {
        "switches": k,
        "words": len(words),
        "pairs": len(pairs[0]),
        "partner_pairs": len(a),
        "index": panel(v, ids, sets, words, pairs, twin),
        "prime": panel(v, primes[ids - 1], sets, words, pairs, twin),
    }


def moment(w):
    return np.dot(w * w, np.roll(w, -1).conj())


def real_pair(x):
    return [round(float(y), 12) for y in (x.real, x.imag)]


def first(sets):
    labels = np.array([2, 3, 43, 107, 109])
    rows = []
    for s in (-1, 1):
        ids, v = path([s])
        assert [P[i - 1] for i in ids] == labels.tolist()
        q = np.abs(v).sum()
        assert np.isclose(q, 8 + 2 * sqrt(2))
        tests = []
        for t in (0, sets["zeros"][0], sets["midpoints"][0]):
            w = v * np.exp(1j * t * np.log(labels))
            tests.append(
                {
                    "frequency": float(t),
                    "power": float(f"{abs(w.sum() / q) ** 2:.14g}"),
                    "log_multiplier_derivative": real_pair(-w.sum()),
                    "energy": round(float(np.vdot(w, w).real), 10),
                    "cubic": real_pair(moment(w)),
                }
            )
        rows.append(
            {
                "sign": s,
                "curvature": float(f"{2 * abs(v @ np.log(labels) / q) ** 2:.14g}"),
                "cases": tests,
            }
        )
    return rows


def run():
    roots = np.array(ordinates()[:6], dtype=float)
    sets = {
        "zeros": roots[:5],
        "midpoints": (roots[:5] + roots[1:]) / 2,
        "grid": np.linspace(roots[0], roots[4], 5),
    }
    primes = np.fromiter(sieve.primerange(2, 2000), dtype=np.int64)
    assert tuple(primes[: len(P)]) == P
    return {
        "frequencies": {s: t.tolist() for s, t in sets.items()},
        "original": first(sets),
        "catalogues": [catalogue(k, primes, sets) for k in (1, 2, 4, 8)],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
