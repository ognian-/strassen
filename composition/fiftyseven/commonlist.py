"""A common set of fourteen measured frequencies on two displaced placements."""

from itertools import combinations
from math import exp
from time import perf_counter

import mpmath as mp
import numpy as np
from sympy import Matrix

from ..fiftyfive._ulamsites import rings, rounded
from ..fiftyfive.ulamrank import diagrams
from ..fiftysix.siteaddress import schedules
from ..fiftysix.sitespectrum import numeric

BANDS = ((8704, 8959), (9216, 9471))
PAIRS = ("2_4", "3_5")
D = 14


def matrices():
    result = []
    V = dict(schedules(4))
    t = np.array(diagrams(4))
    for name in PAIRS:
        x = 8 * np.arange(8) + V[name]
        diff = x[t[:, :, 0]] - x[t[:, :, 1]]
        arg = np.arange(1, 129)[:, None, None] * np.pi / 257
        result.append(np.prod(2 * np.sin(arg * diff), axis=2))
    return np.stack(result)


def normed(A):
    return np.stack([np.linalg.qr(X)[0] for X in A])


def greedy(Q, w, noise):
    X = Q.copy()
    pick = []
    for _ in range(D):
        size = np.maximum(np.sum(X**2, axis=2), 1e-100)
        vote = w @ np.log(size) + noise
        vote[pick] = -np.inf
        p = int(np.argmax(vote))
        pick.append(p)
        U = X[:, p, :] / np.sqrt(size[:, p, None])
        X -= np.einsum("ijk,ik->ij", X, U)[:, :, None] * U[:, None, :]
    return np.array(sorted(pick))


def logs(Q, used):
    return np.linalg.slogdet(Q[:, used, :])[1]


def best(Q, used, m):
    left = np.delete(np.arange(Q.shape[1]), used)
    vol = logs(Q, used)
    rows = Q[:, left, :] @ np.linalg.inv(Q[:, used, :])
    if m == 1:
        ratio = rows
    else:
        z = np.array(list(combinations(range(len(left)), 2)))
        q = np.array(list(combinations(range(len(used)), 2)))
        a, b = z.T
        i, j = q.T
        F = rows[:, a]
        G = rows[:, b]
        ratio = F[:, :, i] * G[:, :, j] - F[:, :, j] * G[:, :, i]
    y = (vol[:, None, None] + np.log(np.maximum(abs(ratio), 1e-150))).min(axis=0)
    s, t = map(int, np.unravel_index(y.argmax(), y.shape))
    new = used.copy()
    if m == 1:
        new[t] = left[s]
    else:
        new[q[t]] = left[z[s]]
    new.sort()
    changed = logs(Q, new).min()
    assert abs(changed - y[s, t]) < 1e-6
    return new, changed - min(vol)


def improve(Q, start, limit):
    x = start
    path = []
    while True:
        for i in range(1, limit + 1):
            y, delta = best(Q, x, i)
            if delta > 1e-9:
                path.append([i, rounded(delta)])
                x = y
                break
        else:
            return x, path


def menu(Q):
    rng = np.random.default_rng(5714)
    num = Q.shape[1]
    designs = {}
    pilots = 0
    for i in range(48):
        w = np.ones(1) if len(Q) == 1 else np.array([i % 7, 6 - i % 7]) / 6
        noise = np.zeros(num) if i < 7 else rng.normal(size=num) * (i % 5 + 1) / 7
        first = greedy(Q, w, noise)
        local, steps = improve(Q, first, 1)
        key = tuple(local.tolist())
        if key not in designs:
            designs[key] = [min(logs(Q, local)), first.tolist(), steps]
        pilots += 1
    gain = -np.inf
    finals = []
    for k in sorted(designs, key=lambda z: (-designs[z][0], z))[:5]:
        y, p = improve(Q, np.array(k), 2)
        val = min(logs(Q, y))
        finals.append([rounded(val), list(k), (y + 1).tolist(), len(p)])
        if val > gain:
            x, gain = y, val
    return x, {
        "pilots": pilots,
        "distinct": len(designs),
        "finalists": finals,
        "log": rounded(gain),
        "exchanges": [[j, rounded(best(Q, x, j)[1])] for j in (1, 2)],
    }


def guard(Q):
    # Every square has determinant bounded by the product of its row norms.
    # Combine the two bounds with nonnegative powers adding to one.
    a = np.log(np.linalg.norm(Q, axis=2))
    scores = []
    for j in range(101):
        w = np.array([j, 100 - j]) / 100
        scores.append((sum(sorted(w @ a)[-D:]), j))
    return min(scores)


def exact(name, sites):
    x = 8 * np.arange(8) + dict(schedules(4))[name]
    root = [pow(195, int(i), 1543) for i in sites]
    assert pow(195, 257, 1543) == 1
    A = Matrix(
        [
            [
                int(
                    np.prod(
                        [
                            pow(z, int(x[i]), 1543) - pow(z, int(x[j]), 1543)
                            for i, j in M
                        ],
                        dtype=object,
                    )
                )
                % 1543
                for M in diagrams(4)
            ]
            for z in root
        ]
    )
    return int(A.det(method="domain-ge")) % 1543


def evaluation(A, Q, used):
    sites = (used + 1).tolist()
    record = {"list": sites, "placement": {}}
    V = dict(schedules(4))
    for i, name in enumerate(PAIRS):
        R = A[i, used, :]
        s = np.linalg.svd(R, compute_uv=False)
        logvolume = logs(Q, used)[i]
        if s[-1] < 1e-10 * s[0]:
            with mp.workdps(70):
                x = (8 * np.arange(8) + V[name]).tolist()
                U = mp.matrix(
                    [
                        [
                            mp.fprod(
                                2 * mp.sin(mp.pi * k * (x[a] - x[b]) / 257)
                                for a, b in P
                            )
                            for P in diagrams(4)
                        ]
                        for k in sites
                    ]
                )
                s = [float(q) for q in mp.svd_r(U, compute_uv=False)]
                logvolume = (
                    float(mp.log(abs(mp.det(U))))
                    - np.linalg.slogdet(A[i].T @ A[i])[1] / 2
                )
        data = {
            "minor": exact(name, sites),
            "singular": rounded(s[-1]),
            "condition": rounded(s[0] / s[-1]),
            "logvolume": rounded(logvolume),
            "actual": [],
        }
        for a, b in BANDS:
            r, h = next(rings(a, b, 4))
            base = (2 * r - 1) ** 2 + 2 + h * np.arange(8)
            grid = (used + 1) * (16 * np.pi * 4 * r / 257)
            data["actual"].append(
                [
                    r,
                    *[
                        numeric(4, base + delta * np.array(V[name]), grid)
                        for delta in (6, 6 * (h // 48))
                    ],
                ]
            )
        record["placement"][name] = data
    return record


def run(times, inputs):
    A = matrices()
    Q = normed(A)
    bound, j = guard(Q)
    output = {"first": evaluation(A, Q, np.arange(D))}
    for group, idx in (("joint", [0, 1]), (PAIRS[0], [0]), (PAIRS[1], [1])):
        t = perf_counter()
        x, T = menu(Q[idx])
        record = evaluation(A, Q, x)
        if group == "joint":
            assert all(y["minor"] for y in record["placement"].values())
            record["bound"] = [rounded(bound), j, rounded(exp((T["log"] - bound) / D))]
        record["local"] = T
        output[group] = record
        times[group] = perf_counter() - t
    return output
