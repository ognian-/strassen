"""Least contiguous price disclosure with the request before or after a query."""

from collections import Counter
from fractions import Fraction
from itertools import chain

from ..twentythree.hybrids import (
    ARCHIVE,
    charges,
    envelope,
    expand,
    matrix,
    schoolbook,
    signed,
)
from .common import get


def groups(options):
    # Every empty extension supplies one interval that cannot be spanned.
    out = []
    i = 0
    while i < len(options):
        z = options[i].copy()
        assert all(z)
        j = i + 1
        obstruction = None
        while j < len(options):
            a = [u & v for u, v in zip(z, options[j])]
            if not all(a):
                obstruction = a.index(0)
                break
            j += 1
            z = a
        out.append([i, j, z, obstruction])
        i = j
    return out


def run(times, inputs):
    panel = get("compiler", ARCHIVE)
    programs = [signed(panel, row) for row in panel["results"]]
    rays = [matrix(panel, r) for r in panel["results"]]
    for v, z in chain(
        [schoolbook()], (expand(r["program"]) for r in get("compiler")["front"])
    ):
        programs.append(v)
        rays.append(z)
    data = charges(programs, rays)
    z = envelope(times, programs, data)
    old = get("hybrids")
    for k in ["rates", "breaks", "failures", "stream"]:
        assert old[k] == z[k]
    opts = z["before"]
    all0 = groups(opts)
    by = []
    for m in range(512):
        seq = groups([[t[m]] for t in opts])
        by.append([[i, j, w[0]] for i, j, w, b in seq])
        assert all(w & opts[h][m] == w for i, j, w in by[-1] for h in range(i, j))
        assert all(not w & opts[j][m] for _, j, w in by[-1][:-1])
    assert sum(len(v) > 1 for v in by) == 178
    # Greedy assigns each boundary tie to the left. Exact equality
    # remains a separate cell in the all-ties decoder.
    for i, j, z0, miss in all0[:-1]:
        assert z["rates"][j - 1] in z["breaks"] and not z0[miss] & opts[j][miss]
    cuts = [z["rates"][j - 1] for _, j, _, _ in all0[:-1]]
    assert sorted(map(Fraction, cuts)) == list(map(Fraction, cuts))
    return dict(
        rates=z["rates"],
        breaks=z["breaks"],
        cells=opts,
        global_groups=all0,
        cuts=cuts,
        request=by,
        hist=Counter(map(len, by)),
        questions=[
            (len(all0) - 1).bit_length(),
            max((len(v) - 1).bit_length() for v in by),
        ],
    )
