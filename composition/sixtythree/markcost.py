"""Exact integral tariff with two anonymous losses and three coordinates."""

import subprocess
from math import gcd
from pathlib import Path
from tempfile import TemporaryDirectory

from ._write import emit


def cross(x, y):
    a, b, c = x
    d, e, f = y
    return b * f - c * e, c * d - a * f, a * e - b * d


def minus(x, y):
    return tuple(a - b for a, b in zip(x, y))


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def family(cap):
    for b in range(1, cap + 1):

        def parts(left, low, x, y, z, b=b):
            if left == 0:
                yield b, (x, y, z)
            for i in range(low, left + 1):
                if i >= 4 and i == low and z & (1 << (cap - i)):
                    continue
                yield from parts(
                    left - i,
                    i,
                    x + (i == 1),
                    y + (i == 2),
                    z + (1 << (cap - i) if i >= 3 else 0),
                )

        yield from parts(b, 1, 0, 0, 0)


def candidates(cap, bound):
    panel = sorted(family(cap))
    ps = set()
    for i, (a, u) in enumerate(panel):
        if a * 7 > bound:
            break
        for j, (b, v) in enumerate(panel[i + 1 :], i + 1):
            if 3 * a + 4 * b > bound:
                break
            for k, (c, w) in enumerate(panel[j + 1 :], j + 1):
                if 3 * a + b + 3 * c > bound:
                    break
                n = cross(minus(v, u), minus(w, u))
                m = dot(n, u)
                if not m:
                    continue
                g = gcd(*n)
                p = tuple(x // g * (1 if m > 0 else -1) for x in (*n, m))
                if p in ps:
                    continue
                ps.add(p)
                # First triple in sorted enumeration is cheapest
                group = [
                    (a1, u1)
                    for a1, u1 in panel
                    if a1 <= bound - (3 * a + b + 2 * c) and dot(p[:3], u1) == p[3]
                ]
                if len(group) >= 4:
                    yield p, group


def exclude(exe, cap, budget):
    lines = [str(budget + 1)]
    for p, g in candidates(cap, budget):
        i = next(i for i in range(3) if p[i])
        assert all(max(v[:2]) <= 15 and v[2] <= 20480 for a, v in g)
        lines.append(
            " ".join(
                [str(len(g))] + [f"{a} {v[(i + 1) % 3]} {v[(i + 2) % 3]}" for a, v in g]
            )
        )
    planes, lists = map(
        int,
        subprocess.check_output(
            [exe], input="\n".join(lines) + "\n", text=True
        ).split(),
    )
    assert planes == len(lines) - 1
    return {"peak": cap, "total": budget, "planes": planes, "lists": lists}


def run():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "test"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        return {
            "exclusions": [exclude(exe, 5, 35), exclude(exe, 15, 26)],
            "panel": [
                [1, 0, 1],
                [4, 1, 0],
                [0, 1, 0],
                [2, 0, 1],
                [0, 1, 0],
                [3, 1, 0],
                [0, 0, 1],
            ],
        }


if __name__ == "__main__":
    emit(run)
