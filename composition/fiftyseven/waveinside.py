"""Centring by arc, then by arc and residue, with paired permutation moments."""

from time import perf_counter

import numpy as np

from ..fiftyfive import ulamfields as lv
from ..fiftyfive._ulamsites import counts, pcg, rounded
from ..fortyseven.common import get
from .wavekey import BANDS, NAMES

REQUIRES = ("wavekey",)
FIELDS = ("cumulative", "prime", "odd", "triple")
K = len(NAMES)


def masked(key, band):
    return np.array(
        [
            key[group]["panels"][NAMES[j]]
            for group in ("fixed", str(band))
            for j in key["hidden"]
        ],
        dtype=float,
    )


def phase(block, n, G):
    z = block + np.arange(n + 2) + 0.5
    log = np.log(z)
    p = np.zeros((len(G), len(z)))
    for f in G.T:
        w = f[:, None]
        angle = w * log
        p -= (np.cos(angle) + 2 * w * np.sin(angle)) / (0.25 + w * w)
    return p, np.diff(p * np.sqrt(z), axis=1)


def permute(n, r, c):
    rng = pcg(570000 + 10 * r + c)
    groups = 30 * (np.arange(len(n)) // r) + n % 30
    ix = np.argsort(groups, kind="stable")
    start = np.r_[0, np.flatnonzero(np.diff(groups[ix])) + 1]
    size = np.diff(np.r_[start, len(n)])
    assert len(size) == 240 and min(size) > 1
    dest = ix.copy()
    for a, h in zip(start, size, strict=True):
        rng.shuffle(dest[a : a + h])
    q = np.empty_like(ix)
    q[ix] = dest
    assert np.array_equal(groups, groups[q])
    return ix, start, size, q


def scores(y, z, p):
    return np.array([np.full(len(z), y @ y), z @ y, (z * z).sum(axis=1), z @ p])


def scalar(y, z, design, odd):
    """The odd target vanishes off odds, so the stronger centring is shared."""
    ix, start, size, q = design
    values = np.vstack([y, z])
    r = values.shape[1] // 8
    groups = values.reshape(len(values), 8, r)
    out = {}
    for name, keep in odd:
        if keep is None:
            clean = groups - groups.mean(axis=2, keepdims=True)
        else:
            W = keep.reshape(8, r)
            assert not np.any(groups[:, ~W])
            clean = (
                groups - groups.sum(axis=2, keepdims=True) / W.sum(axis=1)[:, None] * W
            )
        v = clean.reshape(values.shape)
        out[name] = [scores(v[0], v[1:], v[0, q])]
    # The covariance with the within-cell residual has mean zero and the
    # same conditional variance as the uncentred covariance.
    ordered = values[:, ix]
    means = np.add.reduceat(ordered, start, axis=1) / size
    ordered -= np.repeat(means, size, axis=1)
    norms = np.add.reduceat(ordered**2, start, axis=1)
    var = norms[1:] @ (norms[0] / (size - 1))
    shuffled = np.empty(len(y))
    shuffled[ix] = ordered[0]
    fine = scores(ordered[0], ordered[1:], shuffled[q[ix]])
    for p in out.values():
        p.extend((fine, var[None, :]))
    return {k: np.vstack(t) for k, t in out.items()}


def triples(r, n, baseline, steps, marks, shuffle):
    h = r * 4 // 3
    # The vector of six arc indices is fixed on each fourth of the starts.
    assert h % 4 == 0
    S = np.arange(8 * r).reshape(6, 4, h // 4) // r
    assert np.all(S == S[:, :, :1])
    prob = (baseline / np.log(n)).reshape(6, 4, h // 4)
    shifted = steps.reshape(len(steps), 6, 4, h // 4)
    bits = marks.reshape(6, 4, h // 4)
    control = marks[shuffle].reshape(bits.shape)
    Q = []
    for j in range(4):
        tests = np.concatenate((np.ones((1, 6, h // 4)), 1 + shifted[:, :, j, :]))
        table = lv.triples(prob[:, j, :] * tests)
        actual = counts(bits[:, j, :])[lv.MASKS]
        alternate = counts(control[:, j, :])[lv.MASKS]
        Q.append(np.vstack([actual, table[1:], alternate]) - table[0])
    rows = np.stack(Q, axis=1)
    x = (rows - rows.mean(axis=1, keepdims=True)).reshape(len(rows), -1)
    return scores(x[0], x[1:-1], x[-1])


def experiment(a, b, G, p, weights):
    base = weights[: (2 * a - 1) ** 2 + 1].sum(dtype=np.longdouble)
    out = {
        (c, f): np.zeros((4 if f == "triple" else 9, len(G)))
        for c in (1, 2)
        for f in FIELDS
    }
    for r in range(a, b + 1):
        block = (2 * r - 1) ** 2
        n = 8 * r
        wave, increments = phase(block, n, G)
        for c in (1, 2):
            labels, _, _, _, wheel, logged, _, residue = lv.geometry(
                r, c, p, weights, base
            )
            assert np.array_equal(labels, np.arange(n) + block + c)
            design = permute(labels, r, c)
            z = wave[:, c : c + n]
            steps = increments[:, c - 1 : c + n - 1]
            out[c, "cumulative"] += scalar(residue, z, design, [("whole", None)])[
                "whole"
            ]
            changes = scalar(
                logged - wheel,
                steps * wheel,
                design,
                [("prime", None), ("odd", labels % 2 == 1)],
            )
            for f, m in changes.items():
                out[c, f] += m
            if r % 3 == 0:
                out[c, "triple"] += triples(
                    r, labels, wheel, steps, p[labels], design[-1]
                )
        base += weights[block + 1 : block + 1 + n].sum(dtype=np.longdouble)
    return out


def describe(rows):
    a, b, c, d = rows[:4]
    gain = (2 * b - c) / a
    shuffled = (2 * d - c) / a
    price = {
        "arc": [
            [rounded(t) for t in col]
            for col in np.vstack((a, b, c, d, gain, shuffled)).T
        ],
        "rank": 1 + int((gain[1:] >= gain[0]).sum()),
        "positive": bool(gain[0] > 0),
    }
    if len(rows) > 4:
        a, b, c, d, v = rows[4:]
        upper = np.where(b > 0, v / (v + b * b), 1)
        price["residue"] = [
            [rounded(t) for t in col]
            for col in np.vstack(
                (a, b, c, d, (2 * b - c) / a, (2 * d - c) / a, v, upper)
            ).T
        ]
        price["beats_translation"] = bool(b[0] > b[NAMES.index("translated")])
    return price


def run(times, inputs):
    key = get("wavekey", inputs)
    Gs = {a: masked(key, a) for a, _ in BANDS}
    start = perf_counter()
    p, weights = lv.arithmetic((2 * BANDS[-1][1] + 1) ** 2 + 1)
    times["population"] = perf_counter() - start
    raw = {}
    for a, b in BANDS:
        t = perf_counter()
        raw[a] = experiment(a, b, Gs[a], p, weights)
        times[str(a)] = perf_counter() - t
    # Unmask both scales only after scoring both complete bands.
    rank = np.argsort(key["hidden"])
    result = {}
    for i, kind in enumerate(("fixed", "scaled")):
        for c in (1, 2):
            for f in FIELDS:
                scores = [describe(raw[a][c, f][:, rank + i * K]) for a, _ in BANDS]
                row = {
                    "scores": scores,
                    "passes": all(m["rank"] == 1 and m["positive"] for m in scores),
                }
                if f != "triple":
                    row["corrected"] = rounded(
                        min(1, 16 * max(m["residue"][0][-1] for m in scores))
                    )
                result[f"{kind}/{c}/{f}"] = row
    forecast = result["scaled/1/cumulative"]["scores"]
    return {
        "forecast": all(m["positive"] and m["beats_translation"] for m in forecast),
        "reverse": sum(m["passes"] for m in result.values()),
        "panels": result,
    }
