"""Generate the XXVIII four-way search with two extra IX cuts per box."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight.ceiling import blind_source
from ..twentyeight.common import HERE
from ..twentyeight.equality import replay
from ..twentyeight.last import payload
from ..twentyeight.representations import compiled, prefix, scan, tables
from ..twentyeight.strong import EDITS
from .common import old


def source():
    def patch(s, key, repl):
        assert s.count(key) == 1
        return s.replace(key, repl)

    s = (HERE / "joint_orders.cpp").read_text()
    s = patch(s, '#include "compact.cpp"', (HERE / "compact.cpp").read_text())
    s = patch(
        s,
        "long long work[10];",
        (Path(__file__).with_name("pre.inc")).read_text() + "\nlong long work[10];",
    )
    s = patch(
        s,
        "++work[4];",
        """++work[4];
            Rules fresh;
            auto before=z;
            for(auto &r:pre(z.lo))fresh.compare(t.price,r,1,true,r[0]==r[1]);
            fresh.tidy();
            ++priced;
            all.push_back(&fresh);
            if(!narrow(z,all)){
              ++rejected;
              all.pop_back();all.pop_back();
              continue;
            }
            tighter+=(before.lo!=z.lo||before.hi!=z.hi);""",
    )
    s = patch(s, "nodes += work[5];", "nodes += work[5]; all.pop_back();")
    return patch(
        s,
        "work[5] = nodes;",
        'cout<<-1<<" "<<priced<<" "<<tighter<<" "<<rejected<<" "<<competitors.size()<<endl; work[5] = nodes;',
    )


def search(times, budget, cap, edits):
    letters, info, laws = tables()
    v = old("representations")
    b = old("boundary")
    data = "\n".join(" ".join(map(str, t)) for l in laws for t in l)
    with TemporaryDirectory() as d:
        blind = compiled(d, blind_source(budget + 1), "blind")
        odd = compiled(d, prefix(False, budget + 1), "odd")
        exe = compiled(d, source(), "ix")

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
                [exe], text=True, input="\n".join(payload(budget, i, cap, data, sets))
            )
            rows = [list(map(int, r.split())) for r in txt.splitlines()]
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
            return result

        with ThreadPoolExecutor(4) as pool:
            return dict(budget=budget, cap=cap, results=list(pool.map(one, edits)))


def run(times, inputs):
    return search(times, 144, 1200000, EDITS)
