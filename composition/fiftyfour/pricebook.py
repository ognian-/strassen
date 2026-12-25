"""Same finite prime membership panels, extended past the old signed loop bound."""

import json
from math import gcd, isqrt
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..thirtythree.windows import (
    ARCHIVE,
    BUDGET,
    CONSTANTS,
    SMALL,
    base,
    eligible_masks,
    score,
)

STARTS = range(3952, 5713, 32)


def menus():
    old = json.loads((ARCHIVE / "primes.json").read_text())
    for d in (4, 5):
        frozen = next(a for a in old if a["degree"] == d and a["start"] == 1136)[
            "selected"
        ]["union"]["constants"]
        good = [c for c in CONSTANTS if d == 4 or gcd(c, 15) == 1]
        for k in STARTS:
            B = [base(d, i) for i in range(k, k + 32)]
            M = {c: eligible_masks([b + c for b in B], SMALL) for c in good}
            S = [frozen]
            for j in ("single", "pair", "union", "spectral"):
                S.append(sorted(good, key=lambda c, j=j, M=M: -score(M[c], j))[:BUDGET])
            assert all(len(set(row)) == len(row) == BUDGET for row in S)
            yield d, k, S, B, sorted(set().union(*S))


def run(times, inputs):
    begin = perf_counter()
    jobs = list(menus())
    records = [[z, len(C), *C] for d, k, S, B, C in jobs for z in B]
    highest = max(r[0] + 511 for r in records)
    first = min(i for i in range(3952, 5744) if isqrt(base(5, i) + 511) + 1 >= 2**31)
    too_large = min(
        i
        for i in range(3952, 5744)
        if isqrt(base(5, i) + 511) + 1 + isqrt(isqrt(base(5, i) + 511) + 1) >= 2**31
    )
    assert highest < 2**63 and first == 5405
    lines = [[len(records), isqrt(highest) + 1], *records]
    times["prepare"] = perf_counter() - begin
    with TemporaryDirectory() as d:
        path = Path(d) / "windows"
        src = Path(__file__).with_name("windows.cpp")
        check_output(["g++", "-std=c++20", "-O3", "-fopenmp", src, "-o", path])
        start = perf_counter()
        raw = "\n".join(" ".join(map(str, L)) for L in lines)
        out = iter(check_output([path], text=True, input=raw).splitlines())
        times["replay"] = perf_counter() - start
    table = []
    for d, k, S, B, C in jobs:
        masks = []
        work = []
        for _ in B:
            truth, *fees = next(out).split()
            T = [truth[(c - 1) // 2] for c in C]
            assert len(fees) == len(C) and len(truth) == 256
            work.append(list(map(int, fees)))
            masks.append(hex(sum((v == "1") << j for j, v in enumerate(T))))
        table.append([d, k, S, C, work, masks])
    assert next(out, None) is None
    return {
        "upper": highest,
        "root_plus_one": lines[0][1],
        "first": first,
        "unsafe_bound": too_large,
        "book": table,
    }
