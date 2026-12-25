"""Simultaneous calendar and unit-price checks on all five-answer lifts."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory

import numpy as np

from . import _addresses as ad
from .backup import prove, sufficient, swaps


@lru_cache(maxsize=512)
def views(asks, p):
    """All possible signature words, without permuting equal labels."""
    n = 2 * p
    r = len(asks)
    full = (1 << r) - 1
    sig = tuple(sum(1 << j for j, x in enumerate(asks) if x >> v & 1) for v in range(n))
    count = Counter(sig)
    if len(count) != 2 * r or any(count[k] != count[k ^ full] for k in count):
        return sig, []
    result = set()
    # Start anywhere on the circle. Fix the substitution order and try
    # every possible linear cut in a run afterwards.
    for axes in permutations(range(r)):
        k = sig[0]
        u = []
        for i in axes:
            u.extend([k] * count[k])
            k ^= 1 << i
        if len(u) != p:
            continue
        u += [k ^ full for k in u]
        if Counter(u) != count:
            continue
        for j in range(n):
            result.add(tuple(u[j:] + u[:j]))
    return sig, sorted(result)


def realize(base, sig, patterns, first):
    """Stable within each run. Split equal signatures across the cut explicitly."""
    P = defaultdict(list)
    for x in base:
        P[sig[x]].append(x)
    for pattern in patterns:
        if first and pattern[0] == pattern[-1]:
            k = pattern[0]
            m = pattern.index(next(i for i in pattern if i != k))
            for front in combinations(P[k], m):
                left = {x: iter(v) for x, v in P.items()}
                left[k] = iter([*front, *(x for x in P[k] if x not in front)])
                yield [next(left[s]) for s in pattern]
        else:
            left = {x: iter(v) for x, v in P.items()}
            yield [next(left[s]) for s in pattern]


def paths(p, base, masks):
    masks = sorted(masks)
    best = None
    partitions = 0
    links = 0
    for bit in range(1, (1 << len(masks)) - 1):
        a, b = (
            tuple(x for j, x in enumerate(masks) if bit >> j & 1 == f) for f in (0, 1)
        )
        s, u = views(a, p)
        t, v = views(b, p)
        if not (u and v):
            continue
        partitions += 1
        for H in realize(base, s, u, True):
            x = swaps(base, H)
            if best and len(x) > best[0]:
                continue
            for K in realize(H, t, v, False):
                links += 1
                y = swaps(H, K)
                z = (len(x) + len(y), [x, y], [list(a), list(b)])
                if best is None or z < best:
                    best = z
    return partitions, links, best


def run(times, inputs):
    p = 7
    O, W = ad.route(p, ad.menu(p, "open"))
    R, _ = ad.inverse(p, W)
    m = ad.panel(p)[2][:1716]
    C = R[m]
    table = C[:, np.argsort((C % 2).sum(axis=0), kind="stable")]
    with TemporaryDirectory() as tmp:
        work = str(Path(tmp) / "cost")
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                work,
            ],
            check=True,
        )
        payload = "\n".join(" ".join(map(str, row)) for row in table)
        lines = check_output([work], input=payload, text=True).splitlines()
        U = C[:, np.argsort((abs(C) == 1).sum(axis=0), kind="stable")]
        payload = "\n".join(" ".join(map(str, row)) for row in U)
        exclude = list(
            map(int, check_output([work, "unit"], input=payload, text=True).split())
        )
        assert len(exclude) == 6 and exclude[-1] == 1
        all_units = paths(p, O[-1], [4725, 7106, 6769, 4942, 5748, 5740, 7050])[2]
        assert prove(p, R, O[-1], all_units) == 0
    result = []
    hist = Counter()
    while lines[0].startswith("service"):
        _, h, *j = lines.pop(0).split()
        A = sorted(int(m[int(i)]) for i in j)
        assert sufficient(R, A)
        assert int(h) == np.count_nonzero((abs(R[A]) == 1).sum(axis=0) == 0)
        hist[int(h)] += 1
        n, s, c = paths(p, O[-1], A)
        if c:
            assert prove(p, R, O[-1], c) == int(h)
        result.append([int(h), A, n, s, c])
    binary, *visits = map(int, lines[0].split())
    assert sorted(hist.items()) == [tuple(map(int, l.split())) for l in lines[2:]]
    assert len({tuple(t[1]) for t in result}) == len(result)
    minima = []
    for h, _, _, _, plan in sorted(
        result, key=lambda z: (z[0], z[4][0] if z[4] else 10**9)
    ):
        if plan and (not minima or plan[0] < minima[-1][1][0]):
            minima.append([h, plan])
    return {
        "unit": {"exclude": exclude, "plan": all_units},
        "visits": visits,
        "binary": binary,
        "integral": len(result),
        "two": sum(int(bool(c)) for *_, c in result),
        "frontier": minima,
        "all": sorted(result),
    }
