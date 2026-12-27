"""What can replace winding after a repeated-label or low-precision observation?"""

import json
from itertools import pairwise, product
from math import sqrt
from pathlib import Path
from time import perf_counter

import numpy as np

from ..liv_pilot.flows import chart, punctures, switches, winding
from ._ulamsites import primes, rounded

PILOT = Path(__file__).resolve().parents[2] / "artifacts" / "campaign55_pilot"
BITS = (8, 12, 16, 24)
NAMES = ("true", "quarter", "mid", "threequarter", "uniform", "near")
P = np.flatnonzero(primes(2000))


def frequencies():
    z = np.array(json.loads((PILOT / "waves.json").read_text())["gamma"], float)
    out = {}
    for start in [6, 26]:
        a = z[start - 1 : start + 4]
        b = z[start : start + 5]
        for j, name in enumerate(NAMES[:4]):
            out[f"{start}/{name}"] = a + (b - a) * j / 4
        out[f"{start}/uniform"] = np.linspace(a[0], a[-1], 5)
        out[f"{start}/near"] = a + 0.01
    return out


def geometry(signs, repeat=()):
    ids, parents, vertices = switches(signs)
    if repeat:
        ids = list(ids)
        for t in repeat:
            ids[4 * t + 2] = ids[4 * t + 1]
        vertices = chart(ids, parents)
    z = np.array([complex(x, y) for x, y in vertices])
    v = np.roll(z, -1) - z
    assert v[-1] == -4 * len(signs)
    assert all(v[4 * t + 1] == 0 and v[4 * t + 2] == 2 for t in repeat)
    return np.array(ids), vertices, v


def powers(V, labels, g):
    W = V @ np.exp(1j * np.outer(np.log(labels), g))
    return (np.abs(W) / np.abs(V).sum(axis=1)[:, None]) ** 2


def lags(V, cyclic=False):
    """Integer exact autocorrelations by bounded complex integer sums."""
    raw = np.array(
        [
            np.sum(
                V.conj()
                * (
                    np.roll(V, -j, axis=1)
                    if cyclic
                    else np.pad(V[:, j:], ((0, 0), (0, j)))
                ),
                axis=1,
            )
            for j in range(V.shape[1])
        ]
    ).T
    return np.concatenate([raw.real, raw.imag], axis=1).astype(int)


def collision_masks(values, pairs):
    a, b = pairs
    return np.all(values[a] == values[b], axis=1)


def rotate_check(V, labels, g):
    y = powers(V, labels, g)
    d = np.max(
        np.abs(y - powers(1j * np.roll(V, 1, axis=1), np.roll(labels * 5, 1), g))
    )
    assert d < 1e-11
    return y


def result(x, pairs):
    a, b = pairs
    diff = np.abs(x[a] - x[b])
    sup = diff.max(axis=1)
    euclid = np.linalg.norm(diff, axis=1)
    # The control comparisons are well clear of the measurement boundaries.
    limits = 2.0 ** (1 - np.array(BITS))
    assert min(np.min(np.abs(sup - q)) for q in limits) > 1e-11
    j = int(euclid.argmin())
    if euclid[j] < 1e-12:
        j = int(np.flatnonzero(euclid < 1e-12)[0])
        small = 0
    else:
        small = rounded(euclid[j])
    row = [small, int(a[j]), int(b[j]), *[int(np.sum(sup <= q)) for q in limits]]
    return row


def panel(V, labels, sets, allpairs, partner):
    curves = 2 * (np.abs(V @ np.log(labels)) / np.abs(V).sum(axis=1)) ** 2
    data = {"curvature": curves[:, None]}
    g = np.concatenate(list(sets.values()))
    y = rotate_check(V, labels, g)
    for j, key in enumerate(sets):
        data[key] = y[:, 5 * j : 5 * j + 5]
    return {key: [result(v, allpairs), result(v, partner)] for key, v in data.items()}


def code(k):
    """One marked departure per switch. A pivot followed by decreasing imaginary parts."""
    q = np.ones(4 * k + 1, dtype=complex)
    q[1] = (-1 + 1j) / sqrt(2)
    for j in range(1, k):
        w = 2.0 ** (-j - 3)
        q[4 * j + 1] = sqrt(1 - w * w) - 1j * w
    return q


def reference(k):
    """Paired opposite phase marks plus the turned chord."""
    q = np.ones(4 * k + 1, dtype=complex)
    q[-1] = 1j
    for j in range(k):
        w = 2.0 ** (-j)
        q[4 * j + 1] = sqrt(1 - w * w) + 1j * w
        q[4 * j + 2] = q[4 * j + 1].conjugate()
    return q


def rational_power(V, t):
    """Integer numerator at angular ratio (1+it)/(1-it), denominator (1+t^2)^d."""
    d = len(V) - 1
    den = 1 + t * t
    a, b = 1 - t * t, 2 * t
    re, im = 0, 0
    for j, w in enumerate(V[::-1]):
        re, im = (
            a * re - b * im + den**j * int(w.real),
            b * re + a * im + den**j * int(w.imag),
        )
    y, r = divmod(re * re + im * im, den**d)
    assert r == 0
    return y


def one_angle(V, t, partner):
    k = (V.shape[1] - 1) // 4
    values = [rational_power(row, t) for row in V]
    order = sorted(range(len(values)), key=values.__getitem__)

    def min_pair(pairs):
        q, a, b = min((abs(values[a] - values[b]), int(a), int(b)) for a, b in pairs)
        assert q > 0
        return [
            str(q),
            a,
            b,
            rounded(q / (1 + t * t) ** (4 * k) / (k * (8 + 2 * sqrt(2))) ** 2),
        ]

    return [min_pair(pairwise(order)), min_pair(zip(*partner, strict=True))]


def prices(V, signs, allpairs, partner):
    k = signs.shape[1]
    ell = k * (8 + 2 * sqrt(2))
    t = np.ones(4 * k + 1, dtype=complex)
    t[4 * (k // 2) + 1] = 1j
    q = (np.abs(V @ t) / ell) ** 2
    assert np.allclose(q, (12 + 4 * signs[:, k // 2]) / ell**2)
    assert np.allclose(np.abs(q[partner[0]] - q[partner[1]]), 8 / ell**2)
    v = (np.abs(V @ code(k)) / ell) ** 2
    y = (np.abs(V @ reference(k)) / ell) ** 2
    assert (np.diff(y) < 0).all()
    step = 2 ** (3 - k)
    b = 4 * k - 4 + step / 2
    assert abs(-np.diff(y).max() - (2 * b + step) * step / ell**2) < 1e-13
    gap = np.diff(v)
    # Lexicographic sign order increases the coded power at every step.
    assert gap.min() > 2 ** (1 - k) / ell**2
    return {
        "one_angle": {str(t): one_angle(V, t, partner) for t in (4, 2 * k)},
        "quarter_gap": rounded(8 / ell**2),
        "half_gap": rounded(16 / ell**2),
        "reference": [result(y[:, None], allpairs), result(y[:, None], partner)],
        "coded": [result(v[:, None], allpairs), result(v[:, None], partner)],
        "first_gap": int(gap.argmin()),
    }


def marked(k, sets):
    signs = np.array(list(product((-1, 1), repeat=k)))
    ids = geometry(signs[0])[0]
    V = np.stack([geometry(t)[2] for t in signs])
    ell = np.abs(V).sum(axis=1)
    assert np.allclose(ell, k * (8 + 2 * sqrt(2)))
    allpairs = np.triu_indices(2**k, 1)
    a, b = allpairs
    rev = np.all(signs[a] == -signs[b, ::-1], axis=1)
    assert rev.sum() == 2 ** (k - 1)
    partner = a[rev], b[rev]
    ordinary = collision_masks(lags(V[:, :-1]), allpairs)
    closed = collision_masks(lags(V, True), allpairs)
    assert np.array_equal(ordinary, rev) and np.array_equal(closed, rev)
    assert not collision_masks(lags(V), allpairs).any()
    # Actual rays and the first missing direction from the lag classes.
    rays = punctures(k)
    W = np.array([[winding(geometry(word)[1], p) for p in rays] for word in signs])
    assert np.array_equal(2 * W, signs - 1)
    first = np.argmax(W[partner[0]] != W[partner[1]], axis=1)
    assert np.all(W[partner[0], k // 2] != W[partner[1], k // 2])
    # Analytic continuation of a square root changes sign at odd winding.
    q = rays[k // 2]
    Z = np.cumsum(V, axis=1) - complex(*q) / 2
    angles = np.angle(Z / np.roll(Z, 1, axis=1)).sum(axis=1)
    assert np.allclose(angles, 2 * np.pi * W[:, k // 2])
    assert np.allclose(np.exp(0.5j * angles), signs[:, k // 2])
    # Coprime shortcut clock and constant controls.
    g = np.concatenate(list(sets.values()))
    assert np.max(powers(np.tile(V, 2), np.tile([1, 2], 4 * k + 1), g)) < 1e-24
    assert np.max(powers(V, np.ones(4 * k + 1), g)) < 1e-24
    metadata = {
        "counts": [len(signs), len(a), int(rev.sum()), int(closed.sum())],
        "first_difference": np.bincount(first, minlength=k).tolist(),
        "prices": prices(V, signs, allpairs, partner),
        "panels": {},
    }
    out = metadata["panels"]
    for key, labels in (
        ("prime", P[ids - 1]),
        ("index", ids),
        ("geometric", 2 ** np.arange(4 * k + 1)),
    ):
        out[key] = panel(V, labels, sets, allpairs, partner)
    for name, lost in (("even", range(0, k, 2)), ("all", range(k))):
        X = np.array([geometry(t, lost)[2] for t in signs])
        new = geometry(signs[0], lost)[0]
        q = P[new - 1]
        missing = np.all(
            np.delete(signs, list(lost), axis=1)[a]
            == np.delete(signs, list(lost), axis=1)[b],
            axis=1,
        )
        assert np.array_equal(missing, collision_masks(X, allpairs))
        assert np.max(np.abs((X - V) @ np.exp(1j * np.outer(np.log(q), g)))) < 1e-10
        metadata[f"{name}_erased"] = [int(missing.sum()), int(missing[rev].sum())]
        out[name] = panel(V, q, sets, allpairs, partner)
        out[f"{name}_physical"] = panel(X, q, sets, allpairs, partner)
    return metadata


def run(times, inputs):
    sets = frequencies()
    result = {
        "error_bits": BITS,
        "lengths": {},
        "frequencies": {key: list(map(rounded, x)) for key, x in sets.items()},
    }
    for k in (3, 5, 7, 9):
        stamp = perf_counter()
        result["lengths"][k] = marked(k, sets)
        times[str(k)] = perf_counter() - stamp
    return result
