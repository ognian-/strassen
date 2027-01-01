"""Replay joint extremal noise in original monomials, including new phase banks."""

import argparse
import json
from itertools import combinations, product
from math import prod
from pathlib import Path

import numpy as np

from composition.fiftyeight.turns import enclosures, root
from composition.fiftynine.readout import TGT

from .polelimit import SITE
from .polelimit_front import load


def banks():
    q = 1 + 2**0.5
    x = 2.545792428
    return {
        "prior": dict.fromkeys(SITE, (2, -2)),
        "joint": dict.fromkeys(SITE, (-q, -0.25)),
        "rational": dict.fromkeys(SITE, (-2.4, -0.25)),
        "individual": {
            h: (1 / q, 0.25) if h in "de" else (x, 0.25) if h == "f" else (-q, -2)
            for h in SITE
        },
    }


def chart(e, bank):
    T = [float((a + b) / 2) for a, b in enclosures()[0]]
    X = np.array([root(t, k, e) for k in range(3) for t in T])
    P = np.array([np.ones(9), X.real, X.imag]).T
    z = 1 / X
    lam = np.array([u * u / prod(u - v for v in z if v != u) for u in z])
    D = np.array([lam * z**i * z.conj() ** j for i in range(3) for j in range(3)])
    g = 2 * np.linalg.inv(D)
    G = np.c_[g, -1j * g]

    def real(v):
        return np.r_[v.real, -v.imag]

    frames = []
    projections = []
    for i, h in enumerate(SITE):
        factors = 1 + 1j * np.array([0, 1, *bank[h]])
        d = factors / factors.conj()
        projections.append(np.vstack((d.real, d.imag, np.ones(4))))
        line = z[i] ** np.arange(3)
        frames.append(
            np.array(
                [
                    np.outer(real(a * lam[i] * line), real(line / a)).ravel()
                    for a in factors
                ]
            )
        )
    return P, G, frames, projections


def system(plane, S, skip, hit, pair):
    P, G, frames, projections = plane
    used = []
    totals = []
    forced = []
    names = []
    vectors = []
    for i, h in enumerate(SITE):
        idx = (
            list(pair)
            if h == hit
            else list(range(2 if h in skip else 4 if h in S else 3))
        )
        used.append(idx)
        if len(idx) == 2:
            forced.append(i)
            unit = np.stack((G[i].real, G[i].imag))
            totals.append(np.linalg.solve(projections[i][:2, idx], unit).sum(0))
        names.extend(h + str(j) for j in idx)
        vectors.extend(frames[i][idx])
    assert len(forced) == 3
    sums = P @ np.linalg.solve(P[forced], np.stack(totals))
    space = []
    for i, where in enumerate(used):
        m = min(3, len(where))
        free = projections[i][:m, where[:m]]
        b = np.linalg.solve(free, np.stack((G[i].real, G[i].imag, sums[i]))[:m])
        if len(where) == 4:
            b = np.vstack((b, np.zeros(18)))
            slopes = np.r_[-np.linalg.solve(free, projections[i][:, 3]), 1.0]
            space.append((b, slopes))
        else:
            space.append((b, None))
    return np.stack(vectors), names, space


def optimize(b, s, joint=False, rival=0):
    # Minimize a maximum of affine functions, a signed support description.
    intercept = [b + rival, -b + rival]
    gradient = [s, -s]
    if joint:
        extra = np.stack(
            [
                r * np.eye(4)[i] + t * np.eye(4)[j]
                for i, j in combinations(range(4), 2)
                for r, t in product((-1, 1), repeat=2)
            ]
        )
        intercept.append(extra @ b)
        gradient.append(extra @ s)
    v = np.vstack(intercept)
    a = np.concatenate(gradient)
    upper = a > 0
    lower = a < 0
    u, w = a[upper, None, None], a[None, lower, None]
    price = ((u * v[None, lower, :] - w * v[upper, None, :]) / (u - w)).max(axis=(0, 1))
    if not (upper | lower).all():
        price = np.maximum(price, v[a == 0].max(axis=0))
    y = ((price - v[lower]) / a[lower, None]).max(axis=0)
    coeff = b + s[:, None] * y
    assert np.max(v + a[:, None] * y - price) < 2e-6
    return coeff


def decoders(space):
    local = [b if a is None else optimize(b, a) for b, a in space]
    opt = np.stack([abs(t).max(axis=0) for t in local])
    winners = opt.argmax(axis=0)
    second = np.sort(opt, axis=0)[-2, :]
    both = [row.copy() for row in local]
    for i, (b, s) in enumerate(space):
        jj = winners == i
        if s is not None and np.any(jj):
            both[i][:, jj] = optimize(b[:, jj], s, True, second[jj])
    return np.vstack(local), np.vstack(both)


def inject(matrix, names, C, k, e):
    residual = np.max(abs(matrix.T @ C - TGT))
    assert residual < 1e-5, residual
    order = np.argsort(abs(C), axis=0)[-k:]
    value = np.take_along_axis(abs(C), order, axis=0).sum(axis=0)
    j = int(value.argmax())
    selected = order[:, j]
    rank1 = np.outer(np.arange(1, 7) / 7, np.arange(7, 1, -1) / 8).ravel()
    original = matrix @ rank1
    noisy = original.copy()
    noisy[selected] += np.sign(C[selected, j]) * 1e-9
    defect = float(np.max(abs((noisy - original) @ C)))
    assert abs(defect / 1e-9 / value[j] - 1) < 1e-5
    return [
        round(float(value[j] * abs(e)), 6),
        [names[i] for i in selected],
        j,
        round(defect, 8),
    ]


def run():
    old = [
        ("adefi", "bc", "a"),
        ("adfgi", "bc", "a"),
        ("bcdfhi", "eg", "c"),
        ("abcdfi", "gh", "i"),
        ("acdefi", "gh", "i"),
    ]
    cases = [
        (name, *p)
        for name, group in [
            ("prior", old + [("e", "df", "e")]),
            ("joint", [("e", "df", "e")]),
            ("rational", [("e", "df", "e")]),
            ("individual", [("b", "di", "b"), ("f", "de", "f")]),
        ]
        for p in group
    ]
    report = []
    for e in [-1e-6, 1e-6]:
        plates = {k: chart(e, t) for k, t in banks().items()}
        for name, S, skip, hit in cases:
            result = []
            for pair in combinations(range(4), 2):
                matrix, names, space = system(plates[name], S, skip, hit, pair)
                one, two = decoders(space)
                results = [
                    inject(matrix, names, C, k, e)
                    for C, k in [(one, 1), (one, 2), (two, 2)]
                ]
                assert results[2][0] <= results[1][0] + 2e-6
                result.append([*pair, *results])
            report.append([e, name, S, skip, hit, result])
    phase = load("polelimit_phase")
    for e, name, S, skip, hit, result in report:
        if len(S) > 1:
            continue
        row = phase["prices"][
            {"prior": "prior_2", "joint": "edge_left"}.get(name, name)
        ]
        assert abs(max(r[-1][0] for r in result) - row[-1][0][0] / phase["scale"]) < 0.1
    return {"size": "1e-9", "rows": report}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
