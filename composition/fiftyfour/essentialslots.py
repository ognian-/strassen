"""Independent private-clause enumeration and examples for arbitrary deletion budgets."""

import os
from collections import Counter
from functools import reduce
from itertools import chain, pairwise
from math import perm
from subprocess import check_output

from ..fortyseven.common import get
from ._prioritysets import VARIANTS, Memory, build, catalog


def certificate(M, p):
    word = [M.E[x] for x in p]
    u = reduce(int.__or__, word, 0)
    residual = tuple(
        sorted(reduce(int.__or__, word[:j] + word[j + 1 :], 0) for j in range(len(p)))
    )
    assert len(set(residual)) == len(p) and max(residual) < u
    return u, residual


def proof(M, p, z):
    word = [M.E[x] for x in p]
    tests = []
    for j, f in enumerate(word):
        rest = reduce(int.__or__, word[:j] + word[j + 1 :], M.E[z])
        private = f & ~rest
        assert private
        tests.append((private & -private).bit_length() - 1)
    return [M.example(p), M.example([z])[0], tests]


def solve(M, old, exe):
    raw = check_output(
        [exe], input=M.table(), env={**os.environ, "OMP_NUM_THREADS": "6"}
    )
    lines = [list(map(int, t.split())) for t in raw.splitlines()]
    stats, sets = lines[:6], lines[6:]
    d = max(k for k, n, c in stats if n)
    assert d == max(s for _, s, _, _ in old["profiles"])
    hist = dict(old["sizes"][-1][-1])
    out = {"search": stats, "degree": d, "tail": [hist.get(j, 0) for j in range(d + 1)]}
    if not sets:
        if M.mode == "mid":
            short = [(0, 0), (1, 17), (2, 17), (4, 17), (39, 0), (0, 17)]
        else:
            short = [(k, 0) for k in (0, 10, 12, 17, 24, 4)]
        ids = [M.codes[k * len(VARIANTS[M.mode]) + j] for k, j in short]
        assert len(ids) == d + 1
        out["example"] = proof(M, ids[:-1], ids[-1])
        return out
    # The number of six-letter witnesses is small enough to check all of
    # them again in the complete clause masks. A repeated letter cannot help.
    assert len(sets) == stats[-1][1] and sets == sorted(sets)
    middle = [None] * len(M.E)
    for x, f in zip(M.codes, M.letters, strict=True):
        (m,) = [s for s in M.marks[f % len(M.marks)] if s not in (1, 9)]
        assert middle[x] in (None, m)
        middle[x] = m
    masks = Counter()
    profiles = Counter()
    extended = Counter()
    filler = {}
    best = None
    for p in sets:
        assert sorted(set(p)) == p
        u, residual = certificate(M, p)
        key = (u, residual)
        profiles[key] += 1
        if key not in filler:
            joint = reduce(int.__and__, residual)
            filler[key] = [x for x, f in enumerate(M.E) if not f & ~joint]
        assert filler[key]
        active = tuple(sorted({middle[x] for x in p}))
        masks[active] += 1
        z = min(filler[key], key=lambda x: middle[x] not in active)
        extended[len(set(active) | {middle[z]})] += 1
        option = (len(set(active) | {middle[z]}), len(active), p, z)
        if best is None or option < best:
            best = option
    assert len(profiles) == hist[d] and (2, 53) not in masks
    minsize = min(map(len, masks))
    a, b, p, z = best
    out.update(
        {
            "example": proof(M, p, z),
            "colors": sorted(Counter(map(len, masks.elements())).items()),
            "withFiller": sorted(extended.items()),
            "profileSizes": sorted(Counter(profiles.values()).items()),
            "least": [a, b],
            "smallestSets": sorted(
                [list(t), n] for t, n in masks.items() if len(t) == minsize
            ),
            "mandatory": sorted(set.intersection(*map(set, masks))),
            "used": sorted(set(chain.from_iterable(masks))),
        }
    )
    return out


def run(times, inputs):
    data = catalog(inputs)
    old = get("withdrawals", inputs)
    with build("joinflags") as join, build("essentialslots", ("-fopenmp",)) as exe:
        out = {
            mode: solve(Memory(data, mode, join), old[mode], exe) for mode in VARIANTS
        }
    A, B = [row["tail"] for row in (out["recent"], out["first"])]

    def gap(n):
        return sum(
            (x - y) * perm(n, j) for j, (x, y) in enumerate(zip(A, B, strict=True))
        )

    # Forward differences at nine certify positivity on the entire tail.
    diff = [gap(k) for k in range(9, 9 + len(A))]
    signs = []
    while diff:
        signs.append(diff[0])
        diff = [y - x for x, y in pairwise(diff)]
    assert min(signs) > 0
    return {"modes": out, "recentMinusFirst": signs}
