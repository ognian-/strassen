"""Finite pressure on every newly admissible unrestricted optimum."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtytwo.rightsets_mobile import prior
from ._write import emit

MAIN = r"""
#define DIRECT_ONLY
#include "rightsets_pressure.cpp"

int main(){
 assert(load() && n==4129);
 int z;
 cin>>z;
 vector<ii> paid(z),ask(81);
 for(auto &p:paid)cin>>p.first>>p.second;
 for(auto &p:ask)cin>>p.first>>p.second;
 int j,k;
 while(cin>>j>>k){
    setp(width[ask[j].first],0);
    for(auto p:paid){bool a=assignTo(p.first,p.second);assert(a);}
    while(k--){
       int h;cin>>h;
       assert(assignTo(ask[h].first,ask[h].second));
    }
    int c=countColors();
    auto more=reserve(129);
    auto trail=cascade();
    cout<<j<<" "<<c<<" "<<countColors()<<" "<<trail.size()<<" ";
    for(auto q:trail)cout<<q.first<<" "<<q.second<<" ";
    for(int q:more)cout<<q<<" ";
    cout<<endl;
    undo(0);
 }
}
"""


def run():
    g = prior.lv.extend()
    nodes = sorted(g.nodes)
    times = sorted({y for r in g.dates for y in r})
    idx = {v: i for i, v in enumerate(nodes)}
    table = [[len(idx), 0]]
    table.extend(
        [
            i,
            -1,
            0,
            len(g.next[v]),
            *(w for a, b in g.next[v].items() for w in (a, idx[b])),
        ]
        for i, v in enumerate(nodes)
    )
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "reserve"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-",
                "-std=c++20",
                "-O1",
                "-march=native",
                "-I",
                Path(prior.__file__).parent,
                "-o",
                path,
            ],
            text=True,
            input=MAIN,
        )
        for R, p, ref in zip(
            prior.read("rightsets_eml", 60)["options"][:3],
            prior.read("rightsets_exit", 63)["colors"],
            prior.read("rightsets_palette", 61)["instances"],
            strict=True,
        ):
            Q = R["transfer"]["certificate"]["offers"]
            L = table + [[len(times)]]
            L.extend([idx[v], R["codes"][prior.lv.name(g, v)]] for v in times)
            L.extend(Q)
            cases = []
            for j, t, *_, more in p["changing"]:
                for v in more:
                    cases.append([j, v])
            control = next(j for j, (t, c) in enumerate(Q) if t == 3407)
            cases.append([control, prior.mask(ref["subset"][0])])
            for j, w in cases:
                L.append([j, w.bit_count(), *prior.positions(w)])
            text = check_output(
                [path],
                text=True,
                input="".join(" ".join(map(str, row)) + "\n" for row in L),
            )
            sums = Counter()
            cert = []
            for (j, w), line in zip(cases, text.splitlines(), strict=True):
                m, c, b, t, *V = map(int, line.split())
                assert m == j and c + len(V) - 2 * t == b
                failed = bool(b > 128 or (t and V[2 * t - 1] < 0))
                sums[Q[j][0], failed] += 1
                cert.append([Q[j][0], w, c, b, failed, V[2 * t :], V[: 2 * t]])
            out.append({"rows": cert[:-1], "control": cert[-1]})
    return out


if __name__ == "__main__":
    emit(run)
