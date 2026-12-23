"""Count repeated boxes after eliminating fixed and translating live coordinates."""

import os
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentynine.jones import (
    blind_source,
    compiled,
    old,
    payload,
    prefix,
    scan,
    source,
    tables,
)


def kernel(d, branch=False, exact=False):
    code = source()
    fragment = (Path(__file__).parents[1] / "fortythree/merge.inc").read_text()
    fragment = (
        fragment[: fragment.index("  queue.clear();")]
        + """
    for(auto const& [cd,rules]: relaxed){
        cout<<-3<<" "<<cd.first[0];
        for(auto i:cd.second)cout<<" "<<i;
        for(auto row:rules)for(auto x:row)cout<<" "<<x;
        cout<<endl;
    }
    exit(0);
    }
    """
    )
    if exact:
        fragment = fragment.replace("cd,rules]: relaxed", "cd,rules]: translated")
    for a, b in [
        ("int weights[10],", "thread_local int weights[10]; int "),
        ("Z opt[1024]", "thread_local Z opt[1024]"),
        ("long long work[10];", "thread_local long long work[10];"),
        ("set<Point> found;", "thread_local set<Point> found;"),
        (
            "int main() {",
            fragment + "\nint main() {",
        ),
    ]:
        assert a in code
        code = code.replace(a, b)
    if branch:
        code = code.replace("if (b.hi[i] - b.lo[i] > w)", "if (k<0 && b.hi[i]>b.lo[i])")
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


def search(times, budget, cap, edits, branch=False, signed=None):
    letters, info, laws = tables()
    v = old("representations")
    b = old("boundary")
    data = "\n".join(" ".join(map(str, t)) for law in laws for t in law)
    with TemporaryDirectory() as d:
        blind = compiled(d, blind_source(budget + 1), "blind")
        odd = compiled(d, prefix(False, budget + 1), "odd")
        exe = kernel(d, branch, signed is not None)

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
                env=dict(os.environ, OMP_NUM_THREADS="1"),
                input="\n".join(payload(budget, i, cap, data, sets)),
            )
            rows = [list(map(int, r.split())) for r in txt.splitlines()]
            entries = {tuple(r[1:]) for r in rows if r[0] == -3}
            return entries

        sets = [one(i) for i in edits]
        if signed:
            return signed(sets)
        from itertools import combinations

        return dict(
            sizes=list(map(len, sets)),
            pairs=[
                [edits[i], edits[j], len(sets[i] & sets[j])]
                for i, j in combinations(range(len(sets)), 2)
            ],
        )


def run(times, inputs):
    return search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7), True)
