"""An isolated exterior label may now use any terms in the signed dictionary."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fiftyseven._outstock import combine, params, s


def alphabet():
    (initial, protected, calendar), _, S, _ = params()
    live = set(initial) | S | set(protected) | {x for row in calendar for x in row[1:]}
    col = {s.column(x) for x in live}
    active = sorted(live - set(protected))
    letters = set()
    for x, y in combinations(active, 2):
        u = combine(x, y, 1)
        if u is not None:
            letters.add((x, y, u))
    cuts = defaultdict(list)
    for (i, x), (j, y) in combinations(enumerate(s.F), 2):
        k = s.FI.get(tuple(a + b for a, b in zip(x, y, strict=True)))
        if k is not None:
            cuts[k].append((i, j))
    for u in S:
        for i in range(3):

            def change(r, u=u, i=i):
                return (
                    ((u & (s.NEG - 1)) & ~(127 << (7 * i)))
                    | ((r % 81) << (7 * i))
                    | ((r // 81) * s.NEG)
                )

            for x, y in cuts[s.factor(u, i) + 81 * (u >> 21)]:
                a, b = sorted([change(x), change(y)])
                if not {a, b}.intersection(protected):
                    letters.add((a, b, u))

    def signature(x):
        if x in live:
            return (0, x)
        if s.column(x) in col:
            return (1, s.column(x))
        return (2, 0)

    classes = defaultdict(list)
    hist = Counter()
    for x, y, u in sorted(letters):
        s.axis(x, y, u)
        d = len({x, y, u} - S)
        hist[d] += 1
        if d >= 2:
            classes[(*sorted((signature(x), signature(y))), signature(u))].append(
                (x, y, u)
            )
    return hist, list(classes.values())


def replay(hist, classes, recover=False):
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory

    from ..fiftyseven._outstock import board

    assert hist == {0: 310, 1: 320, 2: 5270, 3: 1} and len(classes) == 753
    here = Path(__file__).parent
    old = here.parent / "fiftyseven"
    prefix = (old / "_bankcut.cpp").read_text().split("int main(")[0]
    code = (here / "_anypair.cpp").read_text().replace("// LEGACY_BANKCUT", prefix)
    data = (
        board()
        + str(len(classes))
        + "\n"
        + "".join(" ".join(map(str, row[0])) + "\n" for row in classes)
    )
    if recover:
        code = "#define FORTY\n" + code
        data += " ".join(str(len(v)) for v in classes) + "\n"
    with TemporaryDirectory() as td:
        prog = Path(td) / "test"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-O3",
                "-I",
                str(here),
                "-I",
                str(old),
                "-o",
                str(prog),
                "-",
            ],
            input=code,
            text=True,
        )
        raw = check_output([prog, "2400000", "64"], input=data, text=True)
        rows = [[t, *map(int, v)] for t, *v in (q.split() for q in raw.splitlines())]
    return {
        "size": sorted(hist.items()),
        "families": [[v[0], len(v)] for v in classes],
        "trial": rows,
    }


def run(times, inputs):
    return replay(*alphabet())
