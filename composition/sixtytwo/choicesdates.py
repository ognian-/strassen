"""Every reversible prefix spelling, including dominated fallback offers."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import outwalk as o
from ..sixtyone.choicesexpiry import bits, cheapest, past
from ._write import emit

EXTRA = r"""
    cout<<"arc "<<a<<" "<<h[a]<<" "<<mask[a];
    if(!h[a]){
      for(int j=1;j<int(slots.size());j++)if(slots[j]==a)cout<<" "<<j;
    }else{
      for(int q:down[a])cout<<" "<<q;
    }
    cout<<"\n";
"""


def family():
    raw = (Path(o.__file__).parent / "_outwalk.cpp").read_text()
    raw = raw.replace("int &v = calendar", EXTRA + "int &v = calendar")
    *_, text = o.jobs()
    with TemporaryDirectory() as d:
        path = Path(d) / "counts"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++20",
                "-O2",
                "-Icomposition/fiftyseven",
                "-",
                "-o",
                str(path),
            ],
            input=raw,
            text=True,
        )
        s = check_output([str(path)], input=text, text=True).split("paid ")[0]
    arcs = [
        list(map(int, l.split()[1:])) for l in s.splitlines() if l.startswith("arc ")
    ]
    trunk = 0
    reach = {}
    calendar = Counter()
    for a, h, m, *prev in arcs[::-1]:
        C = Counter(prev) if not h else sum((reach[i] for i in prev), Counter())
        reach[a] = C
        if h:
            for j, n in C.items():
                calendar[j + h, m] += n
    for a, h, m, *prev in arcs[::-1]:
        if not h:
            for j in prev:
                if j >= 42:
                    trunk |= m
    suffix = {}
    for a, h, m, *prev in arcs:
        if not h:
            for j in prev:
                suffix[j] = m
    mask = 0
    for j in range(129, 0, -1):
        mask |= suffix.get(j, 0)
        if mask:
            calendar[j, mask] += 1
        if j == 42:
            assert mask == trunk
    return arcs, calendar


def run():
    arcs, calendar = family()
    paid = past(61, "choicesexpiry")["paid"]
    full = (1 << 64) - 1
    six = paid["inputs"][-1]
    result = []
    reservations = [m for m, t in paid["original"] if m.bit_count() > 1 and t >= 42]
    for j in sorted({i for i, m in calendar}):
        rows = {m for i, m in calendar if i == j and m.bit_count() > 1}
        best = {m for m in rows if not any(m != h and m & h == m for h in rows)}
        posted = {m for m, t in paid["original"] if t >= j and m.bit_count() > 1}
        assert best == {
            m for m in posted if not any(m != h and m & h == m for h in posted)
        }
        trials = []
        if j in [42, 43, 44]:
            for m in [0, *sorted(best)]:
                solve = cheapest(sorted(rows - {m}) + list(bits(full)), full)
                trials.append(
                    [
                        m,
                        calendar[j, m],
                        len(solve(full)),
                        len(solve(six)),
                        [len(solve(w)) for w in paid["inputs"]],
                        [1 + len(solve(full & ~a)) for a in reservations],
                    ]
                )
            print(j, [(r[:4], min(r[-1])) for r in trials], flush=True)
        result.append(
            [
                j,
                len(rows),
                len(best),
                sum(1 for m in best if calendar[j, m] > 1),
                trials,
            ]
        )
    return {
        "arcs": len(arcs),
        "counts": [
            [j, m, v] for (j, m), v in sorted(calendar.items()) if m.bit_count() > 1
        ],
        "reserves": reservations,
        "dates": result,
    }


if __name__ == "__main__":
    emit(run)
