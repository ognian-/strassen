"""Finite line minimax and the first tariff for delay and pending writes."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive.motiondelay import autom, restart
from ..fiftyfour.lagproof import pilot_patch, rewrite
from ..liv_pilot.frames import VALUES, G, L, record


def cycle(N, C):
    # A label costing more than 15 loses to a literal even with the whole
    # six-bit advantage of a different successor. Ties can be simulated.
    rows = sorted({tuple(x.ravel()) for x in np.minimum(15, C)})
    src = Path(__file__).with_name("_linegame.cpp")
    with TemporaryDirectory() as d:
        path = Path(d) / "game"
        check_output(
            ["g++", "-std=c++20", "-O3", "-march=native", str(src), "-o", str(path)]
        )
        stream = " ".join(
            map(str, [*N.ravel(), len(rows), *(x for t in rows for x in t)])
        )
        out = check_output([str(path)], input=stream, text=True)
    data = [list(map(int, x.split())) for x in out.splitlines()]
    end, _, _, _, base = data[-1]
    shift = data[end][1] - data[base][1]
    period = end - base
    assert shift == data[end][2] - data[base][2]
    assert 8 * shift > 15 * period and shift < 2 * period
    r = [period * x[2] - shift * x[0] for x in data]
    return {
        "bytes": len(rows),
        "sequence": data,
        "start": base,
        "period": period,
        "gain": shift,
        "range": [min(r), max(r)],
    }


def delay(N, C):
    # Same-label replay costs for arbitrary virtual and physical states.
    local = (C[:, :, None, :] - C[:, None, :, :]).max(axis=0)
    d = np.zeros((len(N), len(N)), dtype=np.int16)
    while True:
        t = np.maximum(d, (local + d[N[:, None, :], N[None, :, :]]).max(axis=2))
        if np.array_equal(t, d):
            break
        d = t
    assert d.max() == 6
    v = (C[:, :, :, None] - C[:, :, None, :] + d[N[:, :, None], N[:, None, :]]).max(
        axis=3
    )
    return int(v.min(axis=2).max())


def prices(N, C):
    costs = C[:, 0, None, :] + C.min(axis=2)[:, N[0]][None, :, :]
    E = costs - costs.min(axis=2, keepdims=True)
    immediate = E.max(axis=1).min(axis=1)
    assert immediate.max() == 3
    # Fees 0,1,2,3. Integer branch intercepts and slopes in {0,1}
    # give every real-fee breakpoint without interpolation assumptions.
    rates = np.arange(4, dtype=np.int16)
    samples = []
    for x in map(int, np.flatnonzero(immediate > 0)):
        rec = [record(2, x, j) for j in range(10)]
        z = E[x]
        phase = []
        for r in range(8):
            bills = []
            for j, w in enumerate(rec):
                h = max(0, len(w) - (len(w) + r) % 8)
                T = [i for i, t in enumerate(rec) if t.startswith(w[:h])]
                paid = z[:, T].min(axis=1)
                bills.append(
                    np.minimum(z[:, j, None], paid[:, None] + rates).max(axis=0)
                )
            phase.append(np.min(bills, axis=0).tolist())
        samples.append([x, int(immediate[x]), phase])
    worst = np.max([a[2] for a in samples], axis=0).tolist()
    # Mixed-width comparator. At delay zero both records must have width one.
    # An offline two-byte record pays its prefix and at most 17 further bits.
    u = np.arange(65536, dtype=np.int64)
    pair = np.full(65536, 19)
    for j, w in enumerate(VALUES, 1):
        pair = np.minimum(pair, 8 - 3 * (j == 2) + 2 * np.frexp(abs(u - w))[1])
    U = costs + 2
    excess = U - np.minimum(U.min(axis=2), pair.reshape((256, 256)))[:, :, None]
    M = excess.max(axis=1).min(axis=1)
    return {
        "calls": samples,
        "worst": worst,
        "mixed": [int(M.max()), np.flatnonzero(M == M.max()).tolist()],
    }


def run(times, inputs):
    result = {}
    for mode in (G, L):
        _, N, C = autom(mode)
        result["square" if mode == G else "line"] = {
            "prices": prices(N, C),
            "delay_loss": delay(N, C),
            "restart": restart(mode, C, N),
            "interrupted": rewrite(mode, 3, 3000),
        }
        if mode == L:
            result["periodic"] = cycle(N, C)
    result["pilot"] = pilot_patch(3003)
    return result
