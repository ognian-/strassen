"""Every deadline-12 terminal menu on the two surviving seven-pair schedules."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftyfour import _addresses as ad
from ..fiftyfour import backup, service
from ..fortyseven.common import get
from ._stops import canonical, order_cases

REQUIRES = ("basisstop",)


def schedules(inputs):
    code, O, W, _plan, offer = order_cases()
    yield "old", O[-1], W, offer
    [[_c, _l, k, y, z, gone, added, _d, m]] = get("basisstop", inputs)["all"]
    new = code.copy()
    new[k - 1 : k + 1] = [y, z]
    assert len(y) + len(z) == m
    P, H = ad.route(7, ".".join(new))
    assert P[-1] == O[-1] and [*P[:k], *P[k + 1 :]] == [*O[:k], *O[k + 1 :]]
    L = W.copy()
    for j, w in zip(gone, added, strict=True):
        L[j] = w
    assert sorted(map(canonical, L)) == sorted(map(canonical, H))
    yield "new", P[-1], L, offer


def reach(exe, base, R, offer):
    masks = ad.panel(7)[2][:1716]
    physical = sum(((masks >> k) & 1) << i for i, k in enumerate(base))
    A = R[masks]
    order = np.argsort(np.sum(A % 2, axis=0), kind="stable")
    data = np.column_stack([physical, abs(A[:, order])])
    q = "12\n" + "\n".join(" ".join(map(str, row)) for row in data)
    lines = check_output([exe], input=q, text=True).splitlines()
    tag, *values = lines.pop().split()
    steps = list(map(int, values))
    assert tag == "summary" and steps[4] == len(lines)
    seen = set()
    jobs = []
    for line in lines:
        tag, price, fee, *U = line.split()
        assert tag == "choice"
        ids = tuple(sorted(map(int, masks[list(map(int, U))])))
        assert ids not in seen and len(set(ids)) == 6
        seen.add(ids)
        jobs.append([int(price), int(fee), len(set(ids) - set(offer)), ids])
    assert tuple(sorted(offer)) in seen
    replays = []
    for moves, cost, _, ids in sorted(jobs):
        x = service.paths(7, base, ids)[2]
        assert x and x[0] == moves and backup.prove(7, R, base, x) == cost
        replays.append(x)
    return {"visits": steps, "menus": sorted(jobs), "replays": replays}


def run(times, inputs):
    result = {}
    with TemporaryDirectory() as h:
        exe = Path(h) / "stops"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-Wall",
                "-Wextra",
                "-Wno-return-type",
                Path(__file__).with_name("_terminal.cpp"),
                "-o",
                exe,
            ]
        )
        for name, base, W, offer in schedules(inputs):
            start = perf_counter()
            R, _ = ad.inverse(7, W)
            result[name] = reach(exe, base, R, offer)
            times[name] = perf_counter() - start
    return result
