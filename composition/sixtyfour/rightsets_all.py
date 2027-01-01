"""Reopen the compelled pair after proving its eleven-address exclusion."""

from itertools import combinations, product
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtythree.rightsets_two import inputs, lx, program
from ._write import emit


def prepared():
    """Reuse per-depth scratch arrays. Parent vectors stay live during descent."""
    s = program(12)
    start = s.index("    vector<B> choices[K];")
    end = s.index("    int best", start)
    s = (
        s[:start]
        + """
    static vector<B> slots[K+1][K], temp;
    auto &choices=slots[depth];
    for(auto &v:choices)v.clear();
    """
        + s[end:]
    )
    assert s.count("          vector<B> D;") == 1
    return s.replace("          vector<B> D;", "          auto &D=temp;D.clear();")


def trial(goal, B):
    n, _ranks, data = lx.cases(B, goal)
    assert n == 64
    with TemporaryDirectory() as d:
        path = Path(d) / "all"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O3", "-march=native", "-o", path],
            text=True,
            input=prepared().replace(
                "++labels;", "++labels; if(labels%50000==0) cerr<<labels<<endl;"
            ),
        )
        print("Compiled twelve-address placement", flush=True)
        result = check_output(
            [path], text=True, input="0 " + " ".join(map(str, data)) + "\n"
        )
    idx, labels, wide, *tail = map(int, result.split())
    assert idx == 0
    count = tail[13]
    print("Arrays, placements", labels, count, flush=True)
    assert len(tail) == 14 + count * 12
    return {
        "width": 12,
        "labels": labels,
        "wide": wide,
        "depth": tail[:13],
        "count": count,
        "lists": [tail[14 + 12 * i : 26 + 12 * i] for i in range(count)],
    }


def run():
    T, goal, _groups, B = inputs()
    s = trial(goal, B)
    tables = set()
    paid = set()
    M = lx.expand(B)
    for row in s["lists"]:
        lifts = [[v ^ w for w in M if lx.one(v ^ w)] for v in map(lx.restore, row)]
        assert all(lifts)
        for A in product(*lifts):
            H = lx.span([*B, *A])
            assert len(H) == 14
            key = lx.key(H)
            tables.add(key)
            W = lx.lift([*B, *A], goal)
            assert W and lx.tensor(W) == T
            paid.add(W)
    out = []
    seen = set()
    for H in sorted(tables):
        pool = [v for v in lx.expand(H)[1:] if lx.one(v)]
        if comb(len(pool), 14) > 1000000:
            out.append([H, len(pool), None])
            continue
        n = 0
        for A in combinations(pool, 14):
            W = lx.lift(A, goal)
            if W:
                assert lx.tensor(W) == T
                n += 1
                seen.add(W)
        out.append([H, len(pool), n])
    known = {tuple(sorted(lx.decode(v[1:]))) for v in lx.read("sevenlabels")["packed"]}
    known |= {
        tuple(sorted(lx.decode(v[3]))) for v in lx.read("rightsets_rank", 58)["flips"]
    }
    return {
        "test": s,
        "spans": out,
        "pair": len(paid),
        "total": len(seen),
        "added": sorted(seen - known),
        "missed": len(known - seen),
        "projection": sum(
            len(lx.span(lx.outer(x, y) for x, y, z in W)) < 15 for W in seen
        ),
        "repeat": sum(sum(x == 195 for x, y, z in W) != 1 for W in seen),
    }


if __name__ == "__main__":
    emit(run)
