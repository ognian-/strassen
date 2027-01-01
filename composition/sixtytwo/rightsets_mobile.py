"""Detach one physical source. Preserve its commissioned name on incoming uses."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone import rightsets_palette as prior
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
 int tests;cin >> tests;
 vector<vector<int>> bank(tests);
 for(auto &r:bank){int k;cin>>k;r.resize(k);for(int &x:r)cin>>x;}
 for(int j=-1;j<81;j++){
  if(j>=0)setp(width[ask[j].first],0);
  for(auto p:paid){bool a=assignTo(p.first,p.second);assert(a);}
  int saved=nn;
  for(int i=0;i<tests;i++){
   bool ok=true;
   for(int a:bank[i]) if(ok)ok=assignTo(ask[a].first,ask[a].second);
   if(ok){
     int c=countColors();
     auto more=reserve(129);
     auto trail=cascade();
     cout<<j<<" "<<i<<" "<<c<<" "<<countColors()<<" "<<trail.size()<<" ";
     for(auto q:trail)cout<<q.first<<" "<<q.second<<" ";
     for(int q:more)cout<<q<<" ";
     cout<<endl;
   }
   undo(saved);
  }
  undo(0);
 }
}
"""


def payload(g, nodes, x, p, old):
    times = sorted({y for r in g.dates for y in r})
    index = {v: i for i, v in enumerate(nodes)}
    assert len(index) == 4129 and sum(map(len, g.next.values())) == 17679
    L = [[len(index), 0]]
    L.extend(
        [
            i,
            -1,
            0,
            len(g.next[v]),
            *(w for a, b in g.next[v].items() for w in (a, index[b])),
        ]
        for i, v in enumerate(nodes)
    )
    L.append([len(times)])
    L.extend([index[v], x["codes"][prior.lv.name(g, v)]] for v in times)
    L.extend(x["transfer"]["certificate"]["offers"])
    sets = []
    for e in range(2):
        Q = prior.cuts(p, e)
        assert len(Q) == old["trials"][e]["size"]
        assert all(r[0] in Q for r in old["trials"][e]["closed"])
        if not e:
            sets.extend(Q)
    sets.append(old["subset"][0])
    L.append([len(sets)])
    L.extend([len(S), *S] for S in sets)
    return "".join(" ".join(map(str, r)) + "\n" for r in L), sets


def run():
    old = prior.read("rightsets_palette", 61)
    g = prior.lv.extend()
    out = []
    with TemporaryDirectory() as d:
        path = Path(d) / "price"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-I",
                Path(prior.__file__).parent,
                "-o",
                path,
            ],
            text=True,
            input=MAIN,
        )
        for x, p, q in zip(
            prior.read("rightsets_eml", 60)["options"][:3],
            prior.read("rightsets_equations", 60),
            old["instances"],
            strict=True,
        ):
            raw, sets = payload(g, sorted(g.nodes), x, p, q)
            text = check_output([path], text=True, input=raw)
            counts = Counter()
            survivors = []
            control = []
            for line in text.splitlines():
                j, i, c, b, t, *V = map(int, line.split())
                assert b == c + len(V) - 2 * t
                kind = "small" if i == len(sets) - 1 else "full"
                if j < 0:
                    control.append([i, c, b])
                    continue
                failed = b > 128 or (t and V[2 * t - 1] < 0)
                counts[kind, b, bool(failed)] += 1
                if not failed:
                    survivors.append([i, j, c, b, t, V])
            assert len(control) == 1 + len(q["trials"][0]["closed"]) and all(
                b == 129 for _, _, b in control
            )
            out.append(
                {
                    "offers": x["transfer"]["certificate"]["offers"],
                    "sets": sets,
                    "controls": control,
                    "results": sorted(counts.items()),
                    "unresolved": survivors,
                }
            )
    return out


if __name__ == "__main__":
    emit(run)
