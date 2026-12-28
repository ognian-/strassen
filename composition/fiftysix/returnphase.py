"""A selected winding, a phase slip and one calibrated complex power."""

from itertools import product
from time import perf_counter

import mpmath as mp
import numpy as np

from ..fiftyfive import ulamsigns as lv
from ..fiftyfive._ulamsites import rounded
from .gainlaw import path


def frequencies():
    out = {}
    with mp.workdps(30):
        for start in (11, 31):
            yy = [mp.zetazero(i) for i in range(start, start + 6)]
            assert max(abs(mp.zeta(z)) for z in yy) < mp.mpf("1e-22")
            t = np.array([float(z.imag) for z in yy])
            for i, name in enumerate(lv.NAMES[:4]):
                out[f"{start}/{name}"] = t[:-1] + np.diff(t) * i / 4
            out[f"{start}/uniform"] = np.linspace(t[0], t[-2], 5)
            out[f"{start}/near"] = t[:-1] + 0.01
    return out


def price(x):
    return rounded(float(np.diff(np.sort(x)).min()))


def marked(k, sets):
    if k % 2:
        return lv.marked(k, sets)
    signs = np.array(list(product((-1, 1), repeat=k)))
    ids = lv.geometry(signs[0])[0]
    V = np.stack([lv.geometry(t)[2] for t in signs])
    a, b = np.triu_indices(1 << k, 1)
    rev = np.all(signs[a] == -signs[b, ::-1], axis=1)
    partner = a[rev], b[rev]
    assert int(rev.sum()) == ((1 << k) - (1 << (k // 2))) // 2
    assert np.array_equal(rev, lv.collision_masks(lv.lags(V[:, :-1]), (a, b)))
    assert np.array_equal(rev, lv.collision_masks(lv.lags(V, True), (a, b)))
    assert not lv.collision_masks(lv.lags(V), (a, b)).any()
    rays = lv.punctures(k)
    W = np.array(
        [[lv.winding(lv.geometry(word)[1], p) for p in rays] for word in signs]
    )
    assert np.array_equal(2 * W, signs - 1)
    j = np.argmax(W[a[rev]] != W[b[rev]], axis=1)
    assert np.all(j < k // 2)
    ell = np.abs(V).sum(axis=1)[0]
    for phase, gap in [(1j, 8), (-1, 16)]:
        current = (abs((phase - 1) * V[:, 1:-1:4]) / ell) ** 2
        changes = np.abs(current[partner[0], j] - current[partner[1], j])
        assert np.allclose(changes, gap / ell**2)
    for i in range(k):
        Z = np.cumsum(V, axis=1) - complex(*rays[i]) / 2
        angles = np.angle(Z / np.roll(Z, 1, axis=1)).sum(axis=1)
        assert np.allclose(np.exp(0.5j * angles), signs[:, i])
    g = np.concatenate(list(sets.values()))
    assert np.max(lv.powers(np.tile(V, 2), np.tile([1, 2], 4 * k + 1), g)) < 1e-24
    assert np.max(lv.powers(V, np.ones(4 * k + 1), g)) < 1e-24
    info = {
        "counts": [len(signs), len(a), int(rev.sum()), int(rev.sum())],
        "first_difference": np.bincount(j, minlength=k).tolist(),
        "panels": {},
    }
    info["quarter_gap"] = rounded(8 / ell**2)
    info["half_gap"] = rounded(16 / ell**2)
    out = info["panels"]
    for key, labels in (
        ("prime", lv.P[ids - 1]),
        ("index", ids),
        ("geometric", 2 ** np.arange(4 * k + 1)),
    ):
        out[key] = lv.panel(V, labels, sets, (a, b), partner)
    for key, lost in (("even", range(0, k, 2)), ("all", range(k))):
        X = np.array([lv.geometry(t, lost)[2] for t in signs])
        new = lv.geometry(signs[0], lost)[0]
        labels = lv.P[new - 1]
        missing = np.all(
            np.delete(signs, list(lost), axis=1)[a]
            == np.delete(signs, list(lost), axis=1)[b],
            axis=1,
        )
        assert np.array_equal(missing, lv.collision_masks(X, (a, b)))
        assert np.max(abs((X - V) @ np.exp(1j * np.outer(np.log(labels), g)))) < 1e-10
        info[key + "_erased"] = [int(missing.sum()), int(missing[rev].sum())]
        out[key] = lv.panel(V, labels, sets, (a, b), partner)
        out[key + "_physical"] = lv.panel(X, labels, sets, (a, b), partner)
    return info


def angular(k):
    signs = np.array(list(product((-1, 1), repeat=k)))
    V = np.stack([lv.geometry(t)[2] for t in signs])
    ell = np.abs(V).sum(axis=1)
    q = np.ones(4 * k + 1, dtype=complex)
    q[1:-1:4] = np.exp(1j * np.arccos(0.25) * np.arange(k))
    q[2:-1:4] = np.exp(1j * np.arccos(0.25) * np.arange(1, k + 1))
    seq = [0, 1, 2, 4, 7, 13, 24, 44, 84, 161]
    w = seq[k] - np.array(seq[:k])
    direction = np.ones_like(q)
    direction[-1] = 1j
    direction[1:-1:4] = np.exp(1j * np.arcsin(w / w.max()))
    direction[2:-1:4] = np.conjugate(direction[1:-1:4])
    direction *= -1j
    S = signs @ w
    assert len(set(S)) == 1 << k
    assert np.allclose((V @ direction).real, -4 * k + 2 * S / w.max())
    out = {"weights": w.tolist()}
    for key, u in (
        ("consecutive", q),
        ("turned", -1j * lv.reference(k)),
        ("sum", direction),
        ("coded", lv.code(k)),
    ):
        Z = V @ u
        e = 2 ** ((V * u).real)
        f = 2 ** ((-1j * V * u).real)
        gains = e.prod(axis=1)
        assert np.allclose(np.log2(gains), Z.real) and np.allclose(
            np.log2(f.prod(axis=1)), Z.imag
        )
        assert (
            np.max(
                abs(
                    (np.log2(gains) ** 2 + np.log2(f.prod(axis=1)) ** 2) / ell**2
                    - abs(Z / ell) ** 2
                )
            )
            < 1e-13
        )
        power_gap = price(abs(Z / ell) ** 2)
        log_gap = price(Z.real)
        out[key] = [power_gap, log_gap, price(gains)]
        if key == "consecutive":
            diff = Z - Z[0]
            raw = np.array([path(1, 2, k, 0)(x) for x in range(1 << k)])
            assert np.max(abs(diff.real * (1 << k) - raw)) < 1e-9
            assert np.array_equal(np.sort(raw % (1 << k)), np.arange(1 << k))
            phi = np.pi / 7
            shifted = Z * np.exp(1j * phi)
            rot = shifted[0] / Z[0]
            assert abs(Z[0]) > 1e-8 and np.allclose(shifted / rot, Z)
            # If B acquires C's phase then their sum loses the sign.
            t = q.copy()
            t[1] = t[2]
            assert np.allclose((V @ t)[: 1 << (k - 1)], (V @ t)[1 << (k - 1) :])
            # The winding selected after a collision resolves every genuine pair.
            close = np.triu(abs(abs(Z[:, None]) - abs(Z[None, :])) < 1e-10, 1)
            for i, j in zip(*np.where(close), strict=True):
                t = np.flatnonzero(signs[i] != signs[j])[0]
                point = lv.punctures(k)[t]
                assert lv.winding(lv.geometry(signs[i])[1], point) != lv.winding(
                    lv.geometry(signs[j])[1], point
                )
        if key in ("sum", "turned"):
            assert power_gap > 0 and log_gap > 0
    return out


def run(times, inputs):
    z = frequencies()
    result = {
        "frequencies": {k: list(map(rounded, x)) for k, x in z.items()},
        "bits": lv.BITS,
    }
    for k in range(1, 10):
        stamp = perf_counter()
        if k == 1:
            t = lv.marked(1, z)
        else:
            t = marked(k, z)
        t["same_marks"] = angular(k)
        result[str(k)] = t
        times[str(k)] = perf_counter() - stamp
    return result
