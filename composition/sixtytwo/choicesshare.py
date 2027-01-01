"""Synchronize optimal charged prefixes through every zero-cost tie."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone.choicespayments import past, problem
from ._write import emit

GRAPH = r"""
#define main archived_cut
#include "composition/fiftynine/_freecut.cpp"
#undef main
#include <queue>

using Tag=array<int,4>;
Tag name(Move m){
    if(m.n==1&&m.b>m.c)swap(m.b,m.c);
    if(m.n==2&&m.a>m.b)swap(m.a,m.b);
    return {m.n,m.a,m.b,m.c};
}
int main(){
    setup();
    int n;cin>>n;
    while(n--){
        int x,y,z;
        cin>>x>>y>>z;
        fee.emplace(label(x,y),z);
    }
    for(int i=0,u;i<31;i++)cin>>u;
    int cap;
    State first; first.k=5;
    while(cin>>cap>>first.n>>first.m){
        for(int i=0;i<first.n+first.m;i++)cin>>first.v[i];
        using Arc=tuple<int,int,Tag>;
        vector<vector<Arc>> back(2);
        vector<int> d={cap,0};
        vector<const State*> states={nullptr};
        unordered_map<State,int,Hash,Same> ids;
        states.push_back(&ids.emplace(first,1).first->first);
        using Item=pair<int,int>;
        priority_queue<Item,vector<Item>,greater<Item>> Q;
        Q.emplace(0,1);
        while(!Q.empty()){
            auto [price,i]=Q.top();Q.pop();
            if(d[i]!=price)continue;
            states[i]->branches(true,[&](State& t,Move m){
                int f=m.n==2?cost(m.a,m.b,true):cost(m.b,m.c,false);
                assert(f>=0);
                if(price+f>cap)return;
                t.step();
                if(t.k>=6){
                    assert(price+f==cap);
                    back[0].push_back({i,f,name(m)});return;
                }
                auto [it,ok]=ids.emplace(t,ids.size()+1);
                int k=it->second;
                if(ok){
                    d.push_back(cap+1);back.emplace_back();states.push_back(&it->first);
                }
                if(price+f<=d[k]){
                    back[k].push_back({i,f,name(m)});
                    if(price+f<d[k]){d[k]=price+f;Q.emplace(d[k],k);}
                }
            });
            assert(d.size()<400000);
        }
        queue<int> q;
        vector<bool> seen(d.size());q.push(0);seen[0]=true;
        cout<<"size "<<d.size()-1<<endl;
        while(!q.empty()){
            int k=q.front();q.pop();
            for(auto [i,f,t]:back[k]){
                if(d[i]+f!=d[k])continue;
                cout<<i<<" "<<k<<" "<<f;
                for(int v:t)cout<<" "<<v;
                cout<<"\n";
                if(!seen[i]){seen[i]=true;q.push(i);}
            }
        }
        assert(seen[1]);
    }
}
"""


def read(lines):
    arcs = {}
    n, *rest = lines.splitlines()
    for line in rest:
        i, k, f, *t = map(int, line.split())
        assert arcs.setdefault(i, {}).setdefault(tuple(t), (k, f)) == (k, f)
    return int(n), arcs


def run():
    data = problem() + "\n"
    for cap, (_, _, h, z, *_) in zip(
        (8, 14), past(60, "choicesdebt")["roots"][1:3], strict=True
    ):
        data += " ".join(map(str, [cap, len(h), len(z), *h, *z])) + "\n"
    with TemporaryDirectory() as d:
        path = Path(d) / "sync"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-I.", "-", "-o", str(path)],
            input=GRAPH,
            text=True,
        )
        s = check_output([str(path)], input=data, text=True)
    (n, A), (m, B) = map(read, s.split("size ")[1:])
    path = {}

    def rec(i, j):
        if (i, j) in path:
            assert path[i, j] is not None
            return path[i, j]
        path[i, j] = None
        x, y = A.get(i, {}), B.get(j, {})
        opts = [
            [(t, x[t][1]), *rec(x[t][0], y[t][0])] for t in sorted(x.keys() & y.keys())
        ]
        path[i, j] = max(opts, key=len, default=[])
        return path[i, j]

    shared = rec(1, 1)
    print(n, m, len(A), len(B), len(path), len(shared), flush=True)
    return {
        "states": [n, m],
        "active": [len(A), len(B)],
        "pairs": len(path),
        "longest": shared,
        "arcs": [
            [
                [i, *t, k, f]
                for i, r in sorted(G.items())
                for t, (k, f) in sorted(r.items())
            ]
            for G in (A, B)
        ],
    }


if __name__ == "__main__":
    emit(run)
