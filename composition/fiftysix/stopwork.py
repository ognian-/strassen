"""Directed physical inspections under an installed list bound."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from random import Random
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive._paidnames import MOVABLE, full, menus
from ..fiftyfive.namedwork import matrices
from ..fiftyfive.tiechoice import readings
from ..fiftyfour.smoothcuts import keys
from ..fiftythree.walks import source
from ..fortyseven.common import get, past
from .stoplists import leaves, price

REQUIRES = ("stoplists",)


def lists(z):
    old = menus()[:6]
    for i in range(56180, 56188):
        x = MOVABLE.copy()
        Random(i).shuffle(x)
        old.append(full(x))
    for result in z["studies"]:
        for _, name in result["names"]:
            p = full(name)
            if p not in old:
                old.append(p)
    return old


def physical(menu):
    start = (
        source()
        + str(len(menu))
        + "\n"
        + "".join(" ".join(map(str, row)) + "\n" for row in menu)
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "walk"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name("stopwalk.cpp"),
                "-o",
                path,
            ]
        )

        def solve(chunk):
            raw = check_output(
                [path], input=(start + "".join(str(i) + "\n" for i in chunk)).encode()
            )
            t = np.frombuffer(raw, dtype="=i4").reshape(len(chunk), len(menu), 7)
            assert np.all(t[:, :, 0] == chunk[:, None])
            return t

        with ThreadPoolExecutor(max_workers=2) as pool:
            return np.concatenate(list(pool.map(solve, np.array_split(keys(), 16))))


def score(mask, A, observations, weight, choice, optional):
    v, first, t, f, names, _ = choice
    q = A[first]
    obs = int(len(q) * (first > 0) + q.sum() * (t > 0) + (len(q) - q.sum()) * (f > 0))
    leaves_id = 2 * (1 - q) + 1 - np.where(q, A[t], A[f])
    z = observations[np.arange(len(q)), np.asarray(names)[leaves_id]]
    repaired = np.ones(len(q), dtype=bool)
    modes = []
    for j in range(4):
        rows = leaves_id == j
        out = z[rows].sum(0)
        use = not optional or weight * int(sum(out[3:5]) - sum(out[5:7])) > int(out[2])
        repaired[rows] = use
        modes.append([int(rows.sum()), bool(use)])
    stop = z[repaired].sum(0)
    raw = z[~repaired].sum(0)
    inspections = [int(z[:, 1].sum()), int(stop[2]), obs]
    bills = (stop[5:7] + raw[3:5]).tolist()
    assert v == sum(inspections) + weight * sum(bills)
    return [
        v,
        min(mask, len({n for n, (cnt, _) in zip(names, modes, strict=True) if cnt})),
        first,
        t,
        f,
        names,
        modes,
        inspections,
        bills,
    ]


def assess(data, z):
    old = past(55, "namedwork")
    B = data[:, 0, 0]
    assert len(B) == 116820
    tests, A = readings(B)
    A = np.vstack([np.ones(len(B), dtype=np.int64), A])
    n = A.shape[1]
    N = A.sum(1)
    Q = np.array([0, *([n] * (len(N) - 1))], dtype=np.int64)
    R = np.repeat(np.stack([N, n - N], axis=1)[:, :, None], len(N), axis=2)
    R[:, :, 0] = 0
    S = data[:, :, 3:5].sum(2)
    V = data[:, :, 5:7].sum(2)
    W = data[:, :, 1].astype(np.int64)
    Z = W + data[:, :, 2]
    totals = data.sum(0)
    for i in range(6):
        historical = old["actions"][str(2 * i)]
        assert (
            totals[i, 1] == historical[0][0]
            and totals[i, 3:5].tolist() == historical[2][:2]
        )
    assert totals[0, 2] == 68712979 and sum(totals[0, 5:7]) == 14324342
    P = [matrices(A, M) for M in (S, V, W, Z)]
    rows = []
    for weight in (1000, 10000, 1000000000):
        raw = leaves(P[0] * weight + P[2], (weight * S + W).sum(0))
        repaired = leaves(P[1] * weight + P[3], (weight * V + Z).sum(0))
        L = list(zip(raw, repaired, strict=True))
        for optional in (False, True):
            possibilities = [np.minimum(x, y) if optional else y for x, y in L]
            best = price(possibilities, range(data.shape[1]), question=Q, second=R)
            rows.append(
                [
                    weight,
                    optional,
                    [
                        score(i + 1, A, data, weight, h, optional)
                        for i, h in enumerate(best)
                    ],
                ]
            )
    floor = old["joint"]
    optimum = z["studies"][1]["choices"][-1][0]
    exact = rows[-1][-1][-1]
    assert sum(exact[-1]) == 14323518 + optimum
    return {
        "readings": [None, *tests],
        "names": lists(z),
        "totals": totals[:, 1:].tolist(),
        "prices": rows,
        "unrestricted": floor,
    }


def run(times, inputs):
    z = get("stoplists", inputs)
    return assess(physical(lists(z)), z)
