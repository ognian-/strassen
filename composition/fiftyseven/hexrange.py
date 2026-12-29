"""Integral translates of the half-radius hexagon and the sharp area threshold."""

from fractions import Fraction
from itertools import product
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..liv_pilot.punctures import cells


def board(h):
    centers = [
        (i, j, -i - j)
        for i, j in product(range(-h, h + 1), repeat=2)
        if abs(i + j) <= h
    ]
    sites = [(x - y, y, -x) for (x, y), *_ in cells(2 * h)]
    rows = [
        sum(
            1 << j
            for j, z in enumerate(sites)
            if all(abs(z[i] - 3 * c[i]) < 3 * h for i in range(3))
        )
        for c in centers
    ]
    assert all(t.bit_count() == 6 * h * h for t in rows)
    return centers, rows


def verify(h, reqs, skip, k, v):
    assert len(v) == k
    cover = 0
    bills = []
    for mask in v:
        assert 0 <= mask < 1 << len(reqs)
        cover |= mask
        used = 0
        for j, t in enumerate(reqs):
            if mask >> j & 1:
                used |= t
        bills.append(used.bit_count())
    assert max(bills) <= 12 * h * h
    assert (cover | (1 << skip if skip >= 0 else 0)) == (1 << len(reqs)) - 1
    return bills


def study(h, exe):
    centers, reqs = board(h)
    msg = f"{h} {len(reqs)}\n" + "".join(
        " ".join(str(t >> (64 * i) & (2**64 - 1)) for i in range(6)) + "\n"
        for t in reqs
    )
    sizes, keep, *work = [
        list(map(int, l.split()))
        for l in check_output([str(exe)], input=msg, text=True).splitlines()
    ]
    result = []
    assert len(sizes) == len(keep) and sizes[:2] == [1, len(reqs)]
    for skip, k, found, *body in work:
        visits = body[:k]
        rest = body[k:]
        if found:
            bills = verify(h, reqs, skip, k, rest)
        else:
            assert not rest and skip == -1
            bills = []
        result.append(
            {"omit": skip, "k": k, "nodes": visits, "masks": rest, "charges": bills}
        )
    assert not result[0]["masks"] and all(z["masks"] for z in result[1:])
    assert result[1]["k"] == result[0]["k"] + 1
    if h == 2:
        assert [x["omit"] for x in result[2:]] == list(range(19))
    return {
        "h": h,
        "centers": centers,
        "sizes": sizes,
        "maximal_from": 5 if h == 4 else 1,
        "kept": keep,
        "tests": result,
    }


def limits():
    # Minimum of the quadratic for panels with two wide projections.
    vertex = Fraction(272, 224)
    diff = (112 * vertex**2 - 272 * vertex + 169) / 144
    assert diff > Fraction(1, 40)
    delta = Fraction(1, 20)
    assert 2 * diff > delta
    assert 6 * 6 * (Fraction(12, 9000) + Fraction(6, 9000**2)) < delta
    return {"vertex": vertex, "margin": diff, "central_deficit": delta, "from": 9000}


def run(times, inputs):
    with TemporaryDirectory() as h:
        f = Path(h) / "hexrange"
        source = Path(__file__).with_name("_hexrange.cpp")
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
        return {"area": limits(), "grids": [study(n, f) for n in (2, 3, 4)]}
