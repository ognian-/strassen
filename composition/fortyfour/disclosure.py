"""One-bit extensions of six-input signals, and two deletions in the read stream."""

from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortythree.harmonics import coloring, signals
from .common import get


def predict(g, *_):
    roots = get("harmonics")
    atoms = sorted({x for x, a, b in g})
    cols = {}
    full = (1 << len(atoms)) - 1
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(atoms))
        if v not in (0, full) and full ^ v not in cols:
            cols.setdefault(v, j)
    assert len(cols) == 36

    @cache
    def score(edges):
        return coloring(edges)[0]

    out = []
    for a, b, r, n, one in roots["roots"]:

        def check(m):
            E = [set(), set()]
            for x, i, j in g:
                h = (
                    (m & x).bit_count()
                    ^ (a != 0 and (a & x) == a)
                    ^ (b != 0 and (b & x) == b)
                ) & 1
                E[h].add((i, j))
            return [score(tuple(sorted(e))) for e in E]

        assert max(check(r)) <= 13
        pred = r
        bad = []
        for j in cols.values():
            if (r | a | b) >> j & 1:
                continue
            u = check(r | 1 << j)
            if max(u) <= 13:
                pred |= 1 << j
            else:
                bad.append([j, u])
        assert 1 << (pred ^ r).bit_count() == n and max(check(pred)) <= 13
        out.append([pred, bad])
    assert [z[0] for z in out] == roots["maxima"]
    return [out, score.cache_info().currsize]


def digits():
    words = get("digits")[0][0]
    assert set(words) == {z for z in range(64) if z.bit_count() == 3}
    out = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "digits"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_name("digits.cpp"),
                "-o",
                exe,
            ]
        )
        for flags in [[], ["protected"]]:
            log = [
                list(map(int, t.split()))
                for t in check_output([exe, *flags], text=True).splitlines()
            ]
            n, _, s, *schedule = log[-1]
            seen = set()
            for word in words:
                seq = [word >> j & 1 for j in schedule]
                if s:
                    seq.insert(s, 2)
                subs = {
                    tuple(x for i, x in enumerate(seq) if i not in p)
                    for p in combinations([i for i, x in enumerate(seq) if x != 2], 2)
                }
                assert not seen & subs
                seen.update(subs)
            out.append([log, len(seen)])
    return out


def run(times, inputs):
    return dict(digits=digits(), harmonics=signals(predict))
