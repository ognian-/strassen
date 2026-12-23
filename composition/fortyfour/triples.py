"""Parity lower bounds on signed integer corrections for H4 and 2x2 multiplication."""

from functools import cache
from itertools import combinations_with_replacement, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortytwo.crossing import sites


def run(times, inputs):
    with TemporaryDirectory() as d:
        exe = Path(d) / "triples"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        mm = list(map(int, check_output([exe], text=True).split()))
    terms = {}
    for x, y, s in product(sites(4), sites(4), [1, -1]):
        t = tuple(s * a * b for a in x for b in y)
        m = sum(1 << j for j, z in enumerate(t) if z)
        terms.setdefault(m, []).append(t)
    h = [(-1) ** ((i & j).bit_count()) for i, j in product(range(4), repeat=2)]

    @cache
    def compatible(m, e, budget):
        return [
            (t, budget - sum(t[j] != h[j] for j in range(16) if e >> j & 1))
            for t in terms[m]
            if sum(t[j] != h[j] for j in range(16) if e >> j & 1) <= budget
        ]

    log = []
    for bound in range(1, 4):
        checks = passed = 0
        win = None
        for a, b, c in combinations_with_replacement(sorted(terms), 3):
            floor = 16 - (a ^ b ^ c).bit_count()
            if floor > bound:
                continue
            checks += 1
            for x, p in compatible(a, a & ~(b | c), bound - floor):
                for y, q in compatible(b, b & ~(a | c), p):
                    for z, r in compatible(c, c & ~(a | b), q):
                        passed += 1
                        gap = [t - i - j - k for t, i, j, k in zip(h, x, y, z)]
                        if sum(map(bool, gap)) <= bound:
                            win = [x, y, z, gap]
                            break
                    if win:
                        break
                if win:
                    break
            if win:
                break
        log.append([bound, checks, passed, win])
        if win:
            break
    return dict(multiplication=mm, walsh=log)
