"""Revision over every fixed-service nondominated initial order, including all ties."""

from fractions import Fraction as Q
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from . import jointorders as j

REQUIRES = ("jointorders",)


def detail(free, panels, groups, prior, raw, control):
    rows = iter(raw.splitlines())
    lines = [[] for _ in prior]
    totals = [0] * len(prior)
    for U, G in zip(panels, groups, strict=True):
        for i, (peak, total, old) in enumerate(prior):
            subtotal = int(next(rows))
            totals[i] += subtotal
            policies = []
            for _ in range(int(next(rows))):
                a, b, *order = map(int, next(rows).split())
                policies.append((a, b, [U[k] for k in order]))
            H = j.hull(policies)
            W = [w for t, a, b, w in H]
            compare, tabs = j.direct(U, G, free, W)
            assert [(t, a, b) for t, a, b, w in H] == [
                (t, a, b) for t, a, b, k in compare
            ]
            for T in tabs:
                assert sum(e for z, e, h, g, p in T) == subtotal
                assert all(h + 18 <= peak for z, e, h, g, p in T)
            lines[i].append(H)
    assert next(rows, None) is None
    all_policies = []
    size = []
    for i, bank in enumerate(lines):
        peak, fixed, _ = prior[i]
        assert totals[i] + 18 * 1680 == fixed
        changes = sorted({t for H in bank for t, *_ in H})
        size.append([peak, fixed, len(changes)])
        for t in changes:
            pieces = [j.piece(H, t) for H in bank]
            all_policies.append(
                (
                    18 * 1680 + sum(a for u, a, b, w in pieces),
                    sum(b for u, a, b, w in pieces),
                    [i, [w for u, a, b, w in pieces]],
                )
            )
    H = j.hull(all_policies)
    joint = [(Q(t), a, b, w) for t, a, b, w in control["joint"]]
    old = [(Q(t), a, b, w) for t, a, b, w in control["earlier"]]
    times = sorted({t for t, *_ in joint + old + H})
    gains = []
    for t in times:
        a, b, c = (j.value(curve, t) for curve in (joint, H, old))
        assert a <= b <= c
        gains.append([t, b - a, c - b])
    return {
        "frontiers": size,
        "all": H,
        "gain": max((d, t) for t, d, e in gains),
        "ties": max((e, t) for t, d, e in gains),
        "interval": j.limits(H, *control["late"], control["fixed"]),
    }


def run(times, inputs):
    data = j.data()
    controls = get("jointorders", inputs)
    out = {}
    with TemporaryDirectory() as h:
        f = Path(h) / "orders"
        source = Path(__file__).with_name("_jointorders.cpp")
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(source),
                "-o",
                str(f),
            ],
            check=True,
        )
        for key in ["based", "free"]:
            free = key == "free"
            U, G, old = j.service(*data, free)
            raw = check_output(
                [str(f)],
                input=j.feed(U, G, free, [a - 18 for a, b, w in old]),
                text=True,
            )
            out[key] = detail(free, U, G, old, raw, controls[key])
    return out
