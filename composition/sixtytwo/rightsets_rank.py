"""Last residual triples of binary walk 19. Simultaneous placement and actual lift."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone.rightsets_four import lx, outer, problems, program, span, tensor
from ._write import emit


def inputs():
    T, goal, groups, old, _, _, _ = lx.setup()
    keep, _, spaces = problems(groups, goal)
    rows = []
    for j, b in enumerate(keep):
        n, _, data = lx.cases(b, goal)
        assert n == 64
        data[0] *= -1
        rows.append(" ".join(map(str, [j, *data])))
    return T, goal, groups, set(old), keep, spaces, "\n".join(rows) + "\n"


def audit(lines, tables):
    T, goal, groups, old, keep, spaces, _ = tables
    cases = []
    unique = set()
    marked = Counter()
    for B, line in zip(keep, lines, strict=True):
        j, labels, wide, *tail = map(int, line.split())
        assert j == len(cases) and not wide
        count = tail[12]
        assert len(tail) == 13 + 11 * count
        lists = set()
        widths = []
        for i in range(count):
            Y = [lx.restore(w) for w in tail[13 + 11 * i : 24 + 11 * i]]
            lifts = [[v ^ w for w in lx.expand(B) if lx.one(v ^ w)] for v in Y]
            widths.append([len(L) for L in lifts])
            for columns in product(*lifts):
                W = lx.lift(B + columns, goal)
                assert W and tensor(W) == T
                assert len(span(outer(x, y) for x, y, _ in W)) == 15
                lists.add(W)
                unique.add(W)
        for W in lists:
            for a, b in combinations(W, 2):
                if a[0] == b[0]:
                    assert a[1] != b[1] and a[2] != b[2]
                    marked["different_rulings"] += 1
        given = {W for W in old if set(B) < {outer(y, z) for _, y, z in W}}
        assert given <= lists
        cases.append(
            {
                "triple": B,
                "labels": labels,
                "depth": tail[:12],
                "widths": widths,
                "old": len(given),
                "lifts": len(lists),
            }
        )
    residual = unique - old
    return {
        "cases": cases,
        "spaces": spaces,
        "labels": sum(r["labels"] for r in cases),
        "cosets": sum(len(r["widths"]) for r in cases),
        "repetitions": marked,
        "known": len(unique & old),
        "new": sorted(residual),
        "all": len(unique | old),
        "retained": sorted(
            Counter(
                max(len({outer(y, z) for _, y, z in W} & G) for G in groups)
                for W in unique | old
            ).items()
        ),
    }


def run():
    data = inputs()
    s = program()
    assert s.count("K = 10,") == 1 and "row[14]" in s
    with TemporaryDirectory() as d:
        path = Path(d) / "eleven"
        check_output(
            ["g++", "-std=c++20", "-O3", "-march=native", "-x", "c++", "-", "-o", path],
            input=s.replace("K = 10,", "K = 11,"),
            text=True,
        )
        return audit(check_output([path], text=True, input=data[-1]).splitlines(), data)


if __name__ == "__main__":
    emit(run)
