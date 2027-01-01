"""Classify every eight-term parity trade with some odd support multiplicity."""

from collections import defaultdict
from functools import reduce
from itertools import combinations, combinations_with_replacement
from operator import xor
from pathlib import Path
from subprocess import PIPE, Popen
from subprocess import run as build
from tempfile import TemporaryDirectory

from ..sixtythree.fresh import matching
from ..sixtythree.integral import integral
from ..sixtythree.trades import (
    ADVANCED,
    FIRST,
    WORDS,
    accepts,
    halves,
    installation,
    mask,
)
from ._write import emit


def reduced():
    cuts = list(matching("01234567"))
    vals = [
        sum(
            1 << j
            for j, t in enumerate(cuts)
            if all(len(set(p) & set(w)) == 1 for p in t)
        )
        for w in WORDS[:35]
    ]
    assert len(set(vals)) == 35
    for v in combinations_with_replacement(range(35), 4):
        yield (0, *sorted(v * 2))
    for k in (2, 3, 4):
        table = defaultdict(list)
        counts = 0
        for v in combinations(range(35), k):
            h = reduce(xor, map(vals.__getitem__, v))
            for u in table[h]:
                if u[-1] >= v[0]:
                    continue
                counts += 1
                if k == 3:
                    for x in range(35):
                        yield (1, *sorted((*u, *v, x, x)))
                elif k == 4:
                    yield (2, *u, *v)
            table[h].append(v)
        assert counts == [0, 280, 735][k - 2]


def lines(inputs, rows):
    pos = {w: i for i, w in enumerate(WORDS)}

    def support(w):
        return pos["o" + "".join(sorted(w[-4:]))]

    for g, _ in inputs:
        yield halves(g[0])
    for w in WORDS:
        yield " ".join(
            [halves(rows[w]), *(halves(h[w]) for _, h in inputs), str(support(w))]
        )
    opp = [support("".join(sorted(set("01234567") - set(w)))) for w in WORDS[:70]]
    assert min(opp[:35]) == 35
    yield " ".join(map(str, opp))
    for i in range(7):
        a, b = str(i), str(i + 1)

        def move(w, a=a, b=b):
            v = w.translate(str.maketrans(a + b, b + a))
            return (
                support(v) if v.startswith("o") else pos[v[:2] + "".join(sorted(v[2:]))]
            )

        yield " ".join(str(move(w)) for w in WORDS)
    for t in reduced():
        yield " ".join(map(str, t))


def run():
    rows = {w: mask(w) for w in WORDS}
    inputs = [installation(x, rows) for x in (FIRST, ADVANCED)]
    valid = [[], []]
    counts = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "odd"
        build(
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
        with Popen([exe], stdin=PIPE, stdout=PIPE, text=True) as p:
            out, _ = p.communicate("\n".join(lines(inputs, rows)))
            assert not p.returncode
    for line in out.splitlines():
        key, i, *ids = line.split()
        ids = list(map(int, ids))
        if key == "count":
            counts.append(ids)
            continue
        terms = [WORDS[k] for k in ids]
        assert len(set(terms)) == 8 and not reduce(xor, map(rows.__getitem__, terms))
        assert accepts(terms, *inputs[int(i)])
        valid[int(i)].append(terms)
    assert len(counts) == 3
    return {
        "counts": counts,
        "valid": valid,
        "checks": [
            integral(w, v) if v else []
            for w, v in zip((FIRST, ADVANCED), valid, strict=True)
        ],
    }


if __name__ == "__main__":
    emit(run)
