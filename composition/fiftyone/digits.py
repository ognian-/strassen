"""An address after two deletions. Compare an answer fixed in advance."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def replay(seq):
    D = defaultdict(set)
    for t in range(64):
        if t.bit_count() == 3:
            for a, b in combinations(range(len(seq)), 2):
                D[
                    "".join(
                        str(t >> k & 1) for j, k in enumerate(seq) if j not in (a, b)
                    )
                ].add(t)
    freq = Counter(map(len, D.values()))
    assert max(freq) <= 2
    pairs = Counter(tuple(sorted(x)) for x in D.values() if len(x) == 2)
    diff = [a ^ b for a, b in pairs]
    fixed = [i for i in range(6) if all(m >> i & 1 for m in diff)]
    return [
        dict(freq),
        sorted(pairs.items()),
        fixed,
        dict(Counter(x.bit_count() for x in diff)),
    ]


def run(times, inputs):
    with TemporaryDirectory() as d:
        path = Path(d) / "fibre"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name("fibre.cpp"),
                "-o",
                path,
            ]
        )
        out = []
        for line in check_output([path], text=True).splitlines():
            mode, n, visits, *seq = map(int, line.split())
            r = replay(seq) if seq else None
            if seq:
                diff = [a ^ b for (a, b), c in r[1]]
                r.append(
                    [
                        m
                        for m in range(64)
                        if m.bit_count() == mode and all(x & m for x in diff)
                    ]
                )
                assert r[-1]
            out.append([mode, n, visits, seq, r])
        return out
