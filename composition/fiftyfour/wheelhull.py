"""Sharp radial support in the six labelled wheel coordinates."""

from fractions import Fraction as Q
from itertools import pairwise, product
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftythree._bounds import D, I, band
from ._support import (
    PAIRS,
    RANGE,
    SCALE,
    J,
    K,
    R,
    box,
    local,
    moments,
    obj,
    order,
    piece,
    template,
)
from .common import old


def derivative(mode):
    p = box(mode)
    n = 1 if mode else 3
    partitions = [[a + (b - a) * i // n for i in range(n + 1)] for a, b in p]
    checks = []
    for B in product(*(pairwise(h) for h in partitions)):
        pivots, slope = local(mode, B)
        assert pivots and min(pivots) > 0
        if mode:
            assert slope[0] > 0
        checks.append(pivots)
    return {
        "parts": n,
        "pivots": [min(v) for v in zip(*checks, strict=True)],
        "outward": slope if mode else None,
    }


def run_cpp():
    code = Path(__file__).with_suffix(".cpp")
    original = (code.parents[1] / "fiftythree" / "wheel.cpp").read_text()
    prefix, marker, _ = original.partition("struct Proof {")
    assert marker and "struct Pair {" in prefix
    requests = [order(i) for i in range(2)]
    with TemporaryDirectory() as path:
        root = Path(path) / "wheel54"
        joined = root.with_suffix(".cpp")
        joined.write_text(prefix + code.read_text())
        check_call(
            [
                "g++",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                "-std=c++20",
                joined,
                "-o",
                root,
            ]
        )
        data = "".join(" ".join(map(str, row)) + "\n" for row in requests)
        rows = iter(check_output([root], input=data.encode()).decode().splitlines())
    out = []
    for mode, request in enumerate(requests):
        tag, unit, low, peak = map(int, next(rows).split())
        assert (tag, unit, low) == (mode, SCALE, request[5]) and peak < low
        hist = []
        for line in rows:
            if line == "-1":
                break
            hist.append(list(map(int, line.split())))
        assert sum(Q(n, 1 << d) for d, kind, n in hist) == 1
        assert any(k == 1 for d, k, n in hist) and any(
            k == 6 for d, k, n in hist
        ) == bool(mode)
        out.append(
            dict(
                request=request,
                peak=peak,
                hist=hist,
                leaves=sum(q[-1] for q in hist),
                **derivative(mode),
            )
        )
    assert not list(rows)
    return out


def controls():
    q = old("wheel")
    degree, adjacent = [Q(u["bound"][0], 10**46) for u in q["maxima"]]
    j, k = band(*J), band(*K)
    assert (2 - j - k).l > 0

    def tests(x):
        degrees = [
            sum(z for v, z in zip(PAIRS, x, strict=True) if i in v) for i in range(4)
        ]
        plus = [z + degrees[i] for v, z in zip(PAIRS, x, strict=True) for i in v]
        offered = []
        for pair in PAIRS:
            internal, opposite = [
                next(
                    z
                    for v, z in zip(PAIRS, x, strict=True)
                    if len(set(pair) & set(v)) == u
                )
                for u in (2, 0)
            ]
            cross = sum(
                z for v, z in zip(PAIRS, x, strict=True) if len(set(pair) & set(v)) == 1
            )
            offered.append(obj((cross, internal, opposite), j, k))
        return degrees, plus, offered

    x = [v.a for v in template(band(*RANGE))]
    e, f, h = tests([v * Q(92, 100) for v in x])
    assert max(z.h for z in e) < degree * D and max(z.h for z in f) < adjacent * D
    assert (h[4] - Q("2.09")).l > 0
    a, _b, c = tests([I.from_number(Q(37 if 3 in v else 2, 100)) for v in PAIRS])
    assert a[3].l > Q("1.1") * D and max(z.h for z in c) < 2 * D
    assert q["target"]["opposite"][0] > Q("1.42") * 10**24
    assert Q("1.60") < adjacent
    # All coefficients are independent intervals. The central support
    # alone works for every template throughout the stated input range.
    return {
        "scaled_degree": [v.report() for v in e],
        "scaled_adjacent": max(z.h for z in f) // 10**54 + 1,
        "scaled_support": h[4].report(),
        "star_support": [v.report() for v in c],
        "template": obj(moments(x), j, k).report(),
    }


def run(times, inputs):
    result = run_cpp()
    addresses = [RANGE[0], R, RANGE[1]]
    exact = [piece(q, 0, True) for q in addresses]
    for v in exact:
        assert v["scale"][1] - v["scale"][0] == 1
    tubes = [piece(R + Q(2 * i - 7, 16000), Q(1, 16000)) for i in range(8)]
    assert max(x["support"][1] for x in tubes) < 208 * 10**12
    return {"global": result, "tubes": tubes, "exact": exact, "controls": controls()}
