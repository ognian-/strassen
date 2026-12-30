"""Replay the affine readout through actual rank-one products and physical damage."""

import json
from itertools import combinations, product
from math import prod

import numpy as np

from ..fiftyeight.turns import enclosures, real, root
from ..fiftyseven.contextdate import LINES
from .poles import PHASE

REQUIRES = ("poles",)
FACTORS = (1, 1 + 1j, 1 + 2j, 1 - 2j)
M = np.array([[float(a), float(b), 1.0] for a, b in PHASE]).T
INDEX = "abcdefghi"
TGT = np.array(
    [
        np.kron(t, np.eye(9).reshape(9, 3, 3)[j]).reshape(-1)
        for t in (np.eye(2), np.array([[0, -1], [1, 0]]))
        for j in range(9)
    ]
).T


def setup(ts, e):
    x = np.array([root(t, k, e) for k in range(3) for t in ts])
    points = np.array([np.ones(9), x.real, x.imag]).T
    z = 1 / x
    lam = np.array([u * u / prod(u - v for v in z if v != u) for u in z])
    D = np.array([lam * z**i * z.conj() ** j for i in range(3) for j in range(3)])
    gamma = 2 * np.linalg.inv(D)
    data = np.concatenate((gamma, -1j * gamma), axis=1)

    def linear(v):
        return np.r_[v.real, -v.imag]

    matrices = []
    for i in range(9):
        basis = z[i] ** np.arange(3)
        matrices.append(
            [
                np.outer(linear(a * lam[i] * basis), linear(basis / a)).reshape(-1)
                for a in FACTORS
            ]
        )
    return points, data, np.array(matrices)


def recover(v):
    raw = np.vstack((np.linalg.solve(M[:, :3], v), np.zeros((1, 18))))
    slopes = np.array([-1.2, 3.2, -3.0, 1.0])
    # Smallest interval radius at which all four constraints intersect.
    radius = np.maximum.reduce(
        [
            abs(raw[i] * slopes[j] - raw[j] * slopes[i])
            / (abs(slopes[i]) + abs(slopes[j]))
            for i, j in combinations(range(4), 2)
        ]
    )
    pick = np.max(-raw / slopes[:, None] - radius / abs(slopes[:, None]), axis=0)
    out = raw + slopes[:, None] * pick
    assert np.max(abs(out) - radius) < 2e-6
    return out


def evaluate(chart, skip, sensitive, erased):
    P, targets, raw = chart
    uses = [
        [
            i
            for i in range(2 if h in skip else 4 if h in sensitive else 3)
            if (h, i) not in erased
        ]
        for h in INDEX
    ]
    forced = [i for i, m in enumerate(uses) if len(m) == 2]
    totals = []
    for j in forced:
        z = targets[j]
        totals.append(np.linalg.solve(M[:2, uses[j]], real(z[None, :])).sum(0))
    assert 1 <= len(forced) <= 3
    if len(forced) < 3:
        remaining = [i for i in range(9) if i not in forced]
        extra = max(
            combinations(remaining, 3 - len(forced)),
            key=lambda t: abs(np.linalg.det(P[forced + list(t)])),
        )
        totals.extend(np.zeros((len(extra), 18)))
        forced.extend(extra)
    wanted = P @ np.linalg.solve(P[forced], np.array(totals))
    coeff = []
    slots = []
    for i, arr in enumerate(uses):
        z = targets[i]
        v = np.array([z.real, z.imag, wanted[i]])
        if len(arr) == 4:
            coeff.append(recover(v))
        elif len(arr) == 3:
            coeff.append(np.linalg.solve(M[:, arr], v))
        else:
            coeff.append(np.linalg.solve(M[:2, arr], v[:2]))
        slots.extend((i, j) for j in arr)
    C = np.vstack(coeff)
    readings = np.array([raw[i, j] for i, j in slots])
    residual = np.max(abs(readings.T @ C - TGT))
    assert residual < 1e-5, residual
    i, j = np.unravel_index(abs(C).argmax(), C.shape)
    error = 1.0e-9
    pair = np.outer(np.arange(1, 7) / 7, np.arange(7, 1, -1) / 8).ravel()
    result = readings @ pair
    noisy = result.copy()
    noisy[i] += error
    deviation = np.max(abs((noisy - result) @ C))
    assert abs(deviation / abs(C[i, j]) / error - 1) < 0.00001
    h, t = slots[i]
    return float(abs(C[i, j])), float(residual), [INDEX[h], t, int(j)], float(deviation)


def damaged(chart, t, j, s):
    bills = []
    for pair in combinations(range(4), 2):
        peak, resid, site, error = evaluate(chart, t, s, {(j, r) for r in pair})
        bills.append((peak, pair, site, error, resid))
    cost, lost, slot, error, _ = max(bills)
    return cost, lost, slot, error, max(x[-1] for x in bills)


def run(times, inputs):
    ref = json.loads((inputs / "poles.json").read_text())
    ts = [float((a + b) / 2) for a, b in enclosures()[0]]

    def prediction(line, j):
        return (
            max(
                v[1]
                for h, row in ref["lines"][line]["residues"]
                for pair, v in row.items()
                if pair[0] == j
            )
            / ref["denominator"]
            * (15 / 44 if j != "-" else 1.25)
        )

    benchmarks = []
    examples = []
    for e in (0.001, 0.00001, 0.000001, -0.000001):
        chart = setup(ts, e)
        peakerror = 0.0
        worst = 0.0
        d = {}
        for line in LINES:
            cost, w, _, _ = evaluate(chart, line, "", set())
            worst = max(worst, w)
            peakerror = max(peakerror, abs(cost * abs(e) - prediction(line, "-")))
            for j in line:
                t = line.replace(j, "")
                s = "".join(h for h in INDEX if h not in t)
                price, bad, slot, error, w = damaged(chart, t, j, s)
                worst = max(worst, w)
                d[t] = round(price * abs(e), 5)
                peakerror = max(peakerror, abs(price * abs(e) - prediction(line, j)))
        benchmarks.append([e, d, round(peakerror, 6), int(worst < 0.00001)])
        if abs(e) < 0.000002:
            fee, bad, slot, error, w = damaged(chart, "bc", "a", "adefi")
            assert 5.64 < fee * abs(e) < 5.70
            assert d["ab"] < 6 < d["ac"] and d["bc"] < 5
            examples.append([e, round(fee * abs(e), 5), bad, slot, round(error, 7)])
    chart = setup(ts, 0.0)
    # Split the losses, or pay for b and leave c unbought.
    split = []
    extra = []
    H = "adefghi"
    for j, k in combinations(H, 2):
        for r, t in product(range(4), repeat=2):
            split.append(evaluate(chart, "bc", H, {(j, r), (k, t)})[0])
    for j in H:
        extra.append(damaged(chart, "c", j, H)[0])
    return {
        "rows": benchmarks,
        "one_fault": examples,
        "amplitude": "1/1000000000",
        "split": [len(split), round(max(split), 5)],
        "buy_b": [len(extra) * 6, round(max(extra), 5)],
    }
