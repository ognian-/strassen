"""Binary walk 19 at four retained dyads. The only fresh search tests dependence."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftynine.gocsteplifts import normal, outer, span, tensor
from ..fiftyseven.rightsets import read
from ..sixty import rightsets_rank as lx
from .rightsets_common import emit


def program():
    # Keep LX's entire placement solver, varying only the number of
    # compulsory columns. Three inputs leave eight zero-padded entries,
    # repeating the zero lift. The original deduplication remains in force.
    s = Path(lx.__file__).with_name("rightsets_ten.cpp").read_text()
    old = "assert(n == 32 || n == 64);"
    kept = "i < 16; i *= 2"
    assert s.count(old) == s.count(kept) == 1
    return s.replace(old, "bool three=n<0; n=abs(n); " + old).replace(
        kept, "i < (three ? 8 : 16); i *= 2"
    )


def problems(groups, goal):
    Q = span(goal)
    U = {q: normal(Q, q) for G in groups for q in G}
    seen = {}
    for G in groups:
        for B in combinations(sorted(G), 3):
            r = span(U[x] for x in B)
            seen.setdefault(B, set()).update(
                x for x in G if x not in B and not normal(r, U[x])
            )
    keep = sorted(B for B, v in seen.items() if not v)
    summary = Counter(
        (len(span(U[x] for x in B)), int(bool(v))) for B, v in seen.items()
    )
    spaces = {}
    for j, B in enumerate(keep):
        H = span([*goal, *B])
        assert len(H) == 9
        pool = {x for x in U if not normal(H, x)}
        assert max(len(G & pool) for G in groups) == 3
        spaces.setdefault(lx.key(H), []).append(j)
    return keep, sorted(summary.items()), sorted(spaces.values())


def screen(sets, goal):
    rows = []
    for j, B in enumerate(sets):
        n, _ranks, data = lx.cases(B, goal)
        assert len(B) == 4 or n == 64
        if len(B) == 3:
            data[0] *= -1
        rows.append(" ".join(map(str, [j, *data])))
    with TemporaryDirectory() as d:
        path = Path(d) / "tests"
        check_output(
            ["c++", "-std=c++20", "-O1", "-march=native", "-x", "c++", "-", "-o", path],
            input=program(),
            text=True,
        )
        return check_output(
            [path], text=True, input="\n".join(rows) + "\n"
        ).splitlines()


def run():
    T, goal, groups, old, _, _, info = lx.setup()
    assert len(info) == 9 and len(old) == 387
    for W in old:
        assert [q for q in W if q[0] == 195] == [lx.FIX]
        assert [q for q in W if (q[1] & 54).bit_count() % 2 or q[2] & 4] == [lx.FIX]
    keep, summary, spaces = problems(groups, goal)
    assert len(keep) == 26 and len(spaces) == 20
    extra = tuple(read("rightsets_rank", 60)["labels"]["check"][0])
    rows = screen(keep + [extra], goal)
    report = []
    for index, (B, line) in enumerate(zip(keep, rows[:-1], strict=True)):
        j, labels, wide, *nodes = map(int, line.split())
        assert j == index and wide == nodes.pop() == 0 and len(nodes) == 11
        covered = [W for W in old if set(B) < {outer(y, z) for _, y, z in W}]
        report.append([B, labels, nodes, len(covered)])
    j, labels, wide, *tail = map(int, rows[-1].split())
    assert j == len(keep) and not wide
    count = tail[11]
    assert len(tail) == 12 + 10 * count
    hits = set()
    for q in range(count):
        A = []
        for t in tail[12 + 10 * q : 22 + 10 * q]:
            v = lx.restore(t)
            A.append([v ^ x for x in lx.expand(extra) if lx.one(v ^ x)])
        for P in product(*A):
            W = lx.lift(extra + P, goal)
            assert W in old and tensor(W) == T
            hits.add(W)
    assert len(hits) == 20 and hits == {
        W for W in old if set(extra) < {outer(y, z) for _, y, z in W}
    }
    return {
        "exchange": summary,
        "spaces": spaces,
        "cases": report,
        "positive": [extra, labels, count, len(hits)],
        "census": info,
    }


if __name__ == "__main__":
    emit(run)
