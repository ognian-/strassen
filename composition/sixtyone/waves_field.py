"""Two prespecified complete bands, endpoint controls and projected signed modes."""

import argparse
import json
from itertools import product
from math import pi
from pathlib import Path

import numpy as np

from composition.fiftyeight import _horizons_waves as source
from composition.fiftyfive.ulamfields import PREFIX, WHEEL
from composition.fiftyseven.waveinside import permute, triples
from composition.sixty.instruments_waves import KEY, stable

BANDS = ((180 * 79, 5632), (180 * 83, 6400))
NAMES = [
    "fixed",
    "fixed+.01",
    "fixed-next",
    "scaled",
    "scaled+.01",
    "scaled-next",
    "matched-fixed+.01",
    "matched-fixed-next",
    "matched-scaled+.01",
    "matched-scaled-next",
    "matched-fixed-opposite",
    "matched-scaled-opposite",
]
SIGNS = np.array(list(product((-1, 1), repeat=11)))
RIVALS = (8, 9)
MATCH = [1, 2, 4, 5, 0, 3]
TO = [0, 0, 3, 3, 0, 3]
PHASE = np.array([1.0, 1.0, 1.0, 1.0, -1.0, -1.0])[:, None]


def endpoint(labels, origin, P, step):
    lo = origin - 1
    n = len(labels)
    t = np.arange(1, n + 1) / n
    bases = P[:, lo : lo + n + 1]
    ends = bases[:, [0, -1]] * np.sqrt([labels[0] - 0.5, labels[-1] + 0.5])
    delta = ends[TO] - PHASE * ends[MATCH]
    curve = PHASE * bases[MATCH, 1:] + (
        delta[:, 0, None] + (delta[:, 1:] - delta[:, :1]) * t
    ) / np.sqrt(labels + 0.5)
    jump = step[:, lo : lo + n]
    diff = PHASE * jump[MATCH] + (delta[:, 1:] - delta[:, :1]) / n
    err = abs(delta + PHASE * ends[MATCH] - ends[TO]).max()
    assert err < 1e-10
    return np.vstack((bases[:, 1:], curve)), np.vstack((jump, diff)), delta, err


def score(data):
    q, Y = data[0], data[1:]
    return np.vstack((np.full(len(Y), q @ q), Y @ q, np.einsum("ij,ij->i", Y, Y)))


def mark(r):
    k = r // 180
    assert 180 * k == r and k > 1
    m = 6 * k
    H = np.zeros((2, 2, m))
    H[0, 0, [3 * k - 1, 4 * k - 1]] = [1, -1]
    H[0, 1, [2 * k - 1, 3 * k - 1]] = [-1, 1]
    H[1, 0, [3 * k - 1, 6 * k - 1]] = [1, -1]
    H[1, 1, [2 * k - 1, 6 * k - 1]] = [-1, 1]
    H1 = (H - H[:, :, ::-1]) / 2
    t = np.arange(m) - (m - 1) / 2
    H1 -= ((H1 @ t) / (t @ t))[:, :, None] * t
    proj = H1.reshape(2, -1)
    gram = proj @ proj.T
    assert np.allclose(
        gram, np.array([[2, 1], [1, 2]]) - np.array([[2, 7], [7, 25]]) * k * k / (t @ t)
    )
    return H.reshape(2, -1), proj


def angles(r, anti, ix, labels):
    m = r // 30
    H, P = mark(r)
    back = np.empty_like(ix)
    back[ix] = np.arange(len(ix))
    sides = []
    paired = []
    lifted = anti.copy()
    removed = np.zeros((3, len(anti) - 1))
    for j in range(4):
        sites = 2 * r * j + np.arange(30, 2 * r + 1, 30) - 1
        pos = back[sites]
        assert np.all(np.diff(pos.reshape(2, m), axis=1) == 1)
        assert np.all(labels[sites] % 30 == labels[sites[0]] % 30)
        cells = pos[::m] // m
        paired.append(cells.tolist())
        raw = anti[:, pos]
        reading = raw @ H.T
        assert np.allclose(reading, raw @ P.T, atol=2e-12)
        gram = P @ P.T
        hidden = np.linalg.solve(gram, reading.T).T @ P
        residual = raw - hidden
        lifted[:, pos] = residual
        removed += score(hidden)
        assert abs(residual @ H.T).max() < 2e-11
        # A nonorthogonal surrogate: remove unprojected masks then project again.
        wrong = raw - np.linalg.solve(H @ H.T, reading.T).T @ P
        broken = residual.copy()
        broken[:, :m] *= -1
        sides.append(
            {
                "cells": cells.tolist(),
                "target": reading[0].tolist(),
                "scaled": reading[4].tolist(),
                "wrong_order": (wrong[0] @ H.T).tolist(),
                "one_sign": (broken[0] @ H.T).tolist(),
            }
        )
    return lifted, removed, paired, sides


def bycell(y, waves, labels, r, design, central):
    ix, start, size, noise = design
    m = np.arange(len(y)) - np.repeat(start + (size - 1) / 2, size)
    rev = np.arange(len(m)) - (2 * m).astype(int)
    data = np.vstack((y, waves))
    cells = data[:, ix]
    output = {}
    arcs = data.reshape(len(cells), 8, r)
    output["eight"] = score(
        (arcs - arcs.mean(axis=2, keepdims=True)).reshape(cells.shape)
    )
    L = cells[:, start]
    R = cells[:, start + size - 1]
    endpoints = (L + R) / 2
    slopes = (R - L) / (size - 1)
    paid = (
        cells - np.repeat(endpoints, size, axis=1) - np.repeat(slopes, size, axis=1) * m
    )
    output["paid"] = score(paid)
    oddpaid = (paid - paid[:, rev]) / 2
    output["paid_odd"] = score(oddpaid)
    cells -= np.repeat(np.add.reduceat(cells, start, axis=1) / size, size, axis=1)
    output["residue"] = score(cells)
    fit = np.add.reduceat(cells * m, start, axis=1) / np.add.reduceat(m * m, start)
    cells -= np.repeat(fit, size, axis=1) * m
    output["line"] = score(cells)
    anti = (cells - cells[:, rev]) / 2
    output["before"] = score(anti)
    output["even"] = score(cells - anti)
    detail = []
    pairs = []
    if central:
        anti, output["inherited"], pairs, detail = angles(r, anti, ix, labels)
    else:
        output["inherited"] = np.zeros_like(output["line"])
    output["signed"] = score(anti)
    assert np.allclose(
        output["line"],
        output["signed"] + output["inherited"] + output["even"],
        atol=5e-14,
    )
    # Seed is an independently chosen legal within-cell shuffle before refitting.
    shuffled = data[0, noise[ix]]
    output["shuffle"] = np.array([anti[1:] @ shuffled])
    X = anti[4]
    term = np.add.reduceat(
        anti[0] * np.vstack((X, X - anti[9], X - anti[10])), start, axis=1
    )
    free = term.copy()
    for a, b in pairs:
        term[:, a] += term[:, b]
        term[:, b] = 0
    return output, term, free, detail


def compact(scores):
    d, b, c = scores[:3]
    assert np.all(d == d[0])
    entry = {"energy": d[0], "cross": b.tolist(), "charges": c.tolist()}
    if d[0]:
        entry["gain"] = ((2 * b - c) / d).tolist()
        if len(scores) == 4:
            entry["shuffled"] = ((2 * scores[3] - c) / d).tolist()
    return entry


def orbit(scores, terms, free):
    y = terms.sum(axis=2)
    a = SIGNS @ y
    raw = a[-1]
    b, c = scores[1:3]

    def contrasts(v):
        return np.array([v[3], v[3] - v[8], v[3] - v[9]])

    assert np.allclose(raw, contrasts(b), atol=5e-15)
    count = (a >= raw).sum(axis=0)
    return {
        "gaps": ((2 * raw - contrasts(c)) / scores[0, 0]).tolist(),
        "at_least": count.tolist(),
        "adjusted": np.minimum(1, 12 * count / 2048).tolist(),
        "ring_cross": y.tolist(),
        "legal_span": np.abs(terms).sum(axis=(0, 2)).tolist(),
        "free_span": np.abs(free).sum(axis=(0, 2)).tolist(),
        "legal_variance": (terms**2).sum(axis=(0, 2)).tolist(),
    }


def band(r0, key, src):
    panels = np.array(
        [
            key[group]["panels"][f]
            for group in ("fixed", str(src))
            for f in source.PANELS
        ],
        float,
    )
    a, b = r0 - 5, r0 + 5
    first, last = (2 * a - 1) ** 2, (2 * b + 1) ** 2 + 1
    n0, prefix = source.previous(first)
    mark, L = source.population(first + 1, last)
    n1, right = source.previous(last)
    cumulative = prefix + np.cumsum(L, dtype=np.longdouble)
    assert n1 - n0 == int(mark.sum()) and abs(cumulative[-1] - right) < 1e-5
    storage = {}
    orbit_data = {}
    details = {}
    tax = {1: [0, 0], 2: [0, 0]}
    maxerr = 0.0
    anchor = {}
    for r in range(a, b + 1):
        block = (2 * r - 1) ** 2
        n = 8 * r
        P, step = stable(block, n, panels)
        for c in [1, 2]:
            labels = block + np.arange(n) + c
            w = WHEEL[labels % 30]
            scorep, g, delta, err = endpoint(labels, c, P, step)
            if r == r0:
                anchor[str(c)] = delta.tolist()
            maxerr = max(maxerr, err)
            indexes = labels - first - 1
            X = labels + 0.5
            field = (
                cumulative[indexes]
                - X
                + np.log(2 * pi)
                + np.log1p(-1 / X**2) / 2
                - PREFIX[labels % 30]
            ) / np.sqrt(X)
            prime = mark[indexes] * np.log(labels) - w
            forecast = w * g
            design = permute(labels, r, c)
            tax[c][0] += int(((design[2] // 2) - 1).sum())
            tax[c][1] += int((design[2] // 2 * 2).sum())
            if r % 3 == 0:
                row = triples(r, labels, w, g, mark[indexes], design[-1])
                storage.setdefault(f"{c}/triple", []).append(row)
            for name, Y, Z in [
                ("prime", prime, forecast),
                ("cumulative", field.astype(float), scorep),
            ]:
                tag = f"{c}/{name}"
                panel, term, free, detail = bycell(Y, Z, labels, r, design, r == r0)
                if name == "prime":
                    odd = labels % 2 != 0
                    data = np.vstack((Y, Z)).reshape(len(Z) + 1, 8, r)
                    active = odd.reshape(8, r)
                    clean = (
                        data
                        - (data * active).sum(axis=2, keepdims=True)
                        / active.sum(axis=1, keepdims=True)
                        * active
                    )
                    assert not clean.reshape(len(Z) + 1, -1)[:, ~odd].any()
                    panel["odd_eight"] = score(clean.reshape(len(Z) + 1, -1))
                    if r == r0 and c == 2:
                        assert not np.any(panel["inherited"])
                for mode, row in panel.items():
                    storage.setdefault(tag + "/" + mode, []).append(row)
                orbit_data.setdefault(tag, []).append((term, free))
                if detail:
                    details[tag] = detail
    full = {k: np.sum(v, axis=0) for k, v in storage.items()}
    for tag in orbit_data:
        full[tag + "/signed"] = np.vstack(
            (full[tag + "/signed"], full.pop(tag + "/shuffle"))
        )
    tests = {
        k: orbit(full[k + "/signed"], *map(np.array, zip(*group, strict=True)))
        for k, group in orbit_data.items()
    }
    return {
        "radius": r0,
        "source": src,
        "labels": 88 * r0,
        "primes": n1 - n0,
        "closure": float(cumulative[-1] - right),
        "endpoint_error": maxerr,
        "centre_offsets": anchor,
        "scores": {k: compact(v) for k, v in full.items()},
        "geometry": details,
        "reversals": tests,
        "odd_rank_and_addresses": {str(k): [u - 8, v] for k, (u, v) in tax.items()},
    }


def run():
    key = json.loads(KEY.read_text())
    return {"columns": NAMES, "windows": [band(r0, key, src) for r0, src in BANDS]}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(
        json.dumps(run(), sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"
    )
