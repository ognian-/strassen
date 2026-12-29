"""Follow the smallest primitive relation and price a two-move escape."""

from math import gcd
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import gmpy2 as gm

from ..fortyseven.common import get
from ._descent import change, encode, initial, measure, native
from .readpuncture import check

REQUIRES = ("puncture",)


def cost(g):
    return int(max(map(abs, g))), int(sum(map(abs, g)))


def execute(p, record, direct, barrier):
    W, old, new, g, C, targets = initial(p, record)
    m = len(g)
    n = len(C)
    log = check_output([direct], input=encode(g, C, 1200)).decode().splitlines()
    result = []
    panels = []
    h = [gm.mpz(x) for x in g]
    a = [[gm.mpz(x) for x in b] for b in C + targets]
    start = set(old)

    def verify():
        assert sorted(old + new) == list(range(len(W))) and gcd(*h) == 1
        check(h, W, old)
        caps = measure(h, a[:n])
        caps[1] += m
        for i in [0, n // 2, n - 1]:
            row = a[i]
            assert all(
                sum(row[j] * int(z[j]) for j in z.nonzero()[0].tolist()) == v
                for z, v in zip(W[old].T, W[new[i]], strict=True)
            )
        panels.append(
            {
                "step": len(result),
                "price": cost(h),
                "lowest": int(min(map(abs, h))),
                "unit": sum(abs(x) == 1 for x in h),
                "population": measure(h, a[n:]),
                "catalogue": caps,
                "different": len(start - set(old)),
            }
        )

    def swap(j, i):
        nonlocal h
        entry = [j, i, old[j], new[i]]
        h = change(h, a, i, j)
        old[j], new[i] = new[i], old[j]
        result.append(entry)

    verify()
    for line in log[:-1]:
        head, j, k, checks, bits = line.split()
        assert head == "step"
        prev = cost(h)
        swap(int(j), int(k))
        result[-1].extend([int(checks), int(bits)])
        assert cost(h) < prev and cost(h)[0].bit_length() == int(bits)
        if len(result) <= 2:
            verify()
    verify()
    head, note, u, v = log[-1].split()
    assert head == "local" and cost(h) == (int(u), int(v))
    local = {
        "installed": list(old),
        "relation": list(map(int, h)),
        "cheaper_rejected": int(note),
    }
    T = 128 if p == 7 else 384
    lines = check_output([barrier], input=encode(h, a[:n], T)).decode().splitlines()
    status, *numbers = lines[1].split()
    assert lines[0].split() == ["menu", str(T)]
    if status == "detour":
        _i, j, r, y, z, x1, y1, x2, y2 = map(int, numbers)
        swap(j, r)
        assert cost(h) == (x1, y1)
        verify()
        swap(y, z)
        assert cost(h) == (x2, y2) < (int(u), int(v))
        verify()
    else:
        assert status == "open" and int(numbers[0]) == T
    return {
        "path": result,
        "panels": panels,
        "local": local,
        "barrier": [status, *map(int, numbers)],
        "end": old,
    }


def run(times, inputs):
    result = {}
    with TemporaryDirectory() as loc:
        direct = native(loc)
        escape = native(loc, True)
        for p in (6, 7):
            s = perf_counter()
            result[str(p)] = execute(p, get("puncture", inputs)[str(p)], direct, escape)
            times[str(p)] = perf_counter() - s
    return result
