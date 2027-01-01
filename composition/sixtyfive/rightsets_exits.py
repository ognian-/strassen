"""One more omission on all eighteen released graphs."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfour.rightsets_exit import lv, prior, read
from ._write import emit

MAIN = r"""
#define DIRECT_ONLY
#include "rightsets_pressure.cpp"
using Set=__uint128_t;
Set one(int i){return Set(1)<<i;}
int first(Set s){return uint64_t(s)?countr_zero(uint64_t(s)):64+countr_zero(uint64_t(s>>64));}
int sizeOf(Set s){return popcount(uint64_t(s))+popcount(uint64_t(s>>64));}
Set inputSet(){
    int k;cin>>k;
    Set s=0;while(k--){int i;cin>>i;s|=one(i);}
    return s;
}
vector<ii> ask(81);
int allowance=0,steps=0;
vector<int> witness;
int solve(int depth){
    if(steps>=allowance)return -1;
    steps++;
    auto g=reserve(129);if(countColors()>128)return 0;
    auto h=cascade();if(!h.empty()&&h.back().second==-1)return 0;
    if(depth>=6)return -1;
    vector<int> Y;int x=-1;
    for(int u:border()){
        vector<int>L=choices(u,x<0?5:Y.size());
        if(x<0||L.size()<Y.size()){x=u;Y=move(L);if(Y.size()==1)break;}
    }
    if(x<0){
        int q=-1;
        for(int i=0;i<n;i++)if(parent[i]==i && color[i]<0){q=i;break;}
        if(q>=0 && countColors()>=128)return -1;
        witness.clear();
        for(int i=0;i<n;i++){
            int t=color[findP(i)];
            witness.push_back(t<0?freeColor():t);
        }
        return 1;
    }
    if(Y.size()>=5)return -1;
    if(countColors()<128)Y.push_back(freeColor());
    int r=nn;
    for(int c:Y){
        assert(assignTo(x,c));int b=solve(depth+1);undo(r);
        if(b)return b;
    }
    return 0;
}
int possible,names,unresolved,proved,certified,extra;
vector<int> order_;
void quick(){
    int from=nn;
    for(int q:order_){
      int t=findP(q);
      if(color[t]<0 && !anyColor(t)){
         assert(assignTo(t,freeColor()));
         if(countColors()==129)return;
      }
    }
    undo(from);
    vector<int> mandatory=reserve(129);
    if(countColors()>128){
      // Try the same named violations ahead of the next reserve scan.
      order_.clear();
      for(int q:mandatory)order_.push_back(int(find(id,id+n,q)-id));
    }
}
int start;
void price(Set N,bool control=false){
    possible++;
    Set s=N;
    for(;s;s&=s-1){
        int j=first(s);
        if(!assignTo(ask[j].first,ask[j].second)){
            assert(!control);undo(start);return;
        }
    }
    names++;
    int c=countColors();
    quick();
    auto h=cascade();
    bool dead=countColors()>128||(!h.empty()&&h.back().second==-1);
    int status=0;
    steps=0;
    if(!dead){
        allowance=control?120:min(extra,24);
        status=solve(0);
        if(!control)extra-=steps;
    }
    if(status<0)unresolved++;
    if(status==0)proved++;
    if(status>0)certified++;
    cout<<"C "<<uint64_t(N)<<" "<<uint64_t(N>>64)<<" "<<control<<" "<<c<<" "<<countColors()<<" "<<int(dead)<<" "<<status<<" "<<steps;
    if(status==1)for(int v:witness)cout<<" "<<v;
    cout<<"\n";
    undo(start);
}
void extras(Set Q,Set allowed,int k){
    if(!k){price(Q);return;}
    while(allowed){
        Set s=allowed&-allowed;
        allowed^=s;
        extras(Q^s,allowed,k-1);
    }
}
void visit(const vector<Set>& Z,Set free,Set kept,int k){
    if(Z.empty()){extras(kept,free,k);return;}
    if(!k)return;
    Set U=0,choice=0;
    int lower=0,best=200;
    for(auto M:Z){
        Set A=M&free;if(!A)return;
        if(!(A&U)){U|=A;if(++lower>k)return;}
        if(sizeOf(A)<best){best=sizeOf(A);choice=A;}
    }
    for(Set rest=choice;rest;rest&=rest-1){
        Set x=rest&-rest;
        free^=x;
        vector<Set> G;
        for(Set M:Z)if(!(M&x))G.push_back(M);
        visit(G,free,kept^x,k-1);
    }
}
int main(){
    assert(load()&&n==4129);
    int z;cin>>z;vector<ii> paid(z);
    for(auto &t:paid)cin>>t.first>>t.second;
    for(auto &t:ask)cin>>t.first>>t.second;
    int i,j,h,cores;
    while(cin>>i>>j>>h>>cores){
        setp(width[i],0);setp(width[j],0);
        for(auto p:paid)assert(assignTo(p.first,p.second));
        start=nn;extra=140;
        Set inactive=inputSet(),control=inputSet();
        vector<Set> F(cores);for(auto &u:F)u=inputSet();
        sort(F.begin(),F.end(),[](Set a,Set b){return sizeOf(a)<sizeOf(b);});
        price(control,true);
        Set full=(one(81)-1)^inactive;
        for(int k=h;k<=h+1;k++){
            possible=names=unresolved=proved=certified=0;
            visit(F,full,full,k-sizeOf(inactive));
            cout<<"R "<<k<<" "<<possible<<" "<<names<<" "<<unresolved<<" "<<proved<<" "<<certified<<"\n";
            cerr<<i<<" "<<j<<" "<<k<<" "<<possible<<" "<<names<<" "<<unresolved<<" "<<certified<<endl;
        }
        undo(0);
    }
}
"""


def payload():
    g = lv.extend()
    V = sorted(g.nodes)
    idx = {v: i for i, v in enumerate(V)}
    graph = {i: {a: idx[w] for a, w in g.next[x].items()} for i, x in enumerate(V)}
    paid = sorted({idx[v] for D in g.dates for v in D})
    W = {i: lv.name(g, V[i]) for i in paid}
    prefix = [[len(idx), 0]] + [
        [i, -1, 0, len(d), *(v for a, b in d.items() for v in (a, b))]
        for i, d in graph.items()
    ]
    A = read("rightsets_eml", 60)["options"][:3]
    H = read("rightsets_equations", 60)
    S = read("rightsets_palette", 61)["instances"]
    T = read("rightsets_exit", 64)
    for R, p, old, cases in zip(A, H, S, T, strict=True):
        offers = R["transfer"]["certificate"]["offers"]
        table = prefix + [[len(paid)], *[[i, R["codes"][W[i]]] for i in paid], *offers]
        for row in cases["rows"]:
            one, lift, added, d, _k = row["changed"]
            solo = sorted(set(p["alone"]) - set(one))
            cores = [t for j, t in enumerate(p["cores"]) if j not in lift] + added
            small = old["subset"][0]
            table.extend(
                [
                    [*row["pair"], d, len(cores)],
                    [len(solo), *solo],
                    [len(small), *small],
                    *[[len(c), *c] for c in cores],
                ]
            )
        yield "".join(" ".join(map(str, row)) + "\n" for row in table), cases


def run():
    data = []
    with TemporaryDirectory() as d:
        path = Path(d) / "exit"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-",
                "-std=c++20",
                "-O2",
                "-march=native",
                "-I",
                Path(prior.__file__).parent,
                "-o",
                path,
            ],
            text=True,
            input=MAIN,
        )
        for text, previous in payload():
            lines = check_output([path], text=True, input=text)
            records = []
            Q = []
            for row in lines.splitlines():
                h, *t = row.split()
                y = list(map(int, t))
                if h == "C":
                    a, b, *z = y
                    Q.append([a + (b << 64), *z])
                else:
                    d, n, c, missing, no, yes = y
                    assert c == missing + no + yes
                    if not len(records) % 2:
                        old = previous["rows"][len(records) // 2]
                        assert old["count"] == c and old["changed"][3:] == [d, n]
                        assert not missing and not yes
                    records.append(
                        {
                            "dropped": d,
                            "candidates": n,
                            "consistent": c,
                            "remaining": missing,
                            "failed": no,
                            "complete": yes,
                            "proofs": Q,
                        }
                    )
                    Q = []
            assert len(records) == 12
            data.append(records)
    return data


if __name__ == "__main__":
    emit(run)
