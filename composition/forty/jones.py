"""Solve each distinct reduced root and its two subtrees once."""

from ..twentynine.jones import (
    source,
    tables,
    old,
    scan,
    prefix,
    compiled,
    blind_source,
    payload,
    replay,
)
from .common import get
from pathlib import Path
from subprocess import check_output
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import os


def kernel(d):
    code = source()
    for a, b in [
        ("int weights[10],", "thread_local int weights[10]; int "),
        ("Z opt[1024]", "thread_local Z opt[1024]"),
        ("long long work[10];", "thread_local long long work[10];"),
        ("set<Point> found;", "thread_local set<Point> found;"),
        (
            "int main() {",
            Path(__file__).with_name("merge.inc").read_text() + "\nint main() {",
        ),
    ]:
        assert a in code
        code = code.replace(a, b)
    lo = code.index("            work[5] = 0;")
    hi = code.index("all.pop_back();", code.index("nodes += work[5];", lo))
    code = code[:lo] + "retain(z, all); " + code[hi:]
    pos = code.index('    cout << "1";')
    pos = code.rindex("  for", 0, pos)
    code = code[:pos] + "solve_boxes(nodes);\n" + code[pos:]
    src = Path(d) / "memo.cpp"
    src.write_text("#include <numeric>\n" + code)
    exe = src.with_suffix("")
    check_output(
        ["g++", "-std=c++20", "-O3", "-march=native", "-fopenmp", src, "-o", exe]
    )
    return exe


def search(times, budget, cap, edits):
    letters, info, laws = tables()
    v = old("representations")
    b = old("boundary")
    data = "\n".join(" ".join(map(str, t)) for law in laws for t in law)
    with TemporaryDirectory() as d:
        blind = compiled(d, blind_source(budget + 1), "blind")
        odd = compiled(d, prefix(False, budget + 1), "odd")
        exe = kernel(d)

        def one(i):
            pre = scan(blind, i, laws[0], True)
            extra = scan(odd, i, laws[1])
            sets = [
                [r[2:] for r in v[i]["post"] if r[0] == side and r[1] <= budget]
                for side in (1, 0)
            ]
            sets[1].extend(r[2:] for r in b[i] if r[1] <= budget)
            sets.append(
                sorted({tuple(r[2:]) for r in v[i]["pre"] + pre if r[1] <= budget})
            )
            sets.append([r[2:] for r in extra if r[0] == 1])
            txt = check_output(
                [exe],
                text=True,
                env=dict(os.environ, OMP_NUM_THREADS=str({0: 2, 1: 4, 4: 2}.get(i, 1))),
                input="\n".join(payload(budget, i, cap, data, sets)),
            )
            rows = [list(map(int, r.split())) for r in txt.splitlines()]
            assert rows[1][0] == -2
            memo = rows.pop(1)[1:]
            assert rows[-2][0] == -1
            rest = [
                [r[1:], [t[j] for t, j in zip(sets, r[1:], strict=True)]]
                for r in rows[1:-2]
                if not r[0]
            ]
            result = dict(
                edit=i,
                initial=list(map(len, sets)),
                filtered=rows[0],
                work=rows[-1],
                cuts=rows[-2][1:],
                unresolved=rest,
                counts=[r[1:] for r in rows[1:-2] if r[0]],
            )
            assert len(rest) == rows[-1][-1]
            if result["counts"]:
                best = min(result["counts"], key=lambda w: (sum(w), w))
                result["winner"] = replay(letters, info, best, i)
                assert result["winner"][0][1]
            if budget == 224:
                assert result == next(
                    r for r in get("jones")["results"] if r["edit"] == i
                )
            return dict(result, memo=memo)

        with ThreadPoolExecutor(6) as pool:
            return dict(budget=budget, cap=cap, results=list(pool.map(one, edits)))


def run(times, inputs):
    return search(times, 224, 800000000, (0, 1, 2, 4, 6, 7))
