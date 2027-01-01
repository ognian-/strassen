"""Refine unresolved vertices of a cheapest relaxed policy. All costs integral."""

from fractions import Fraction
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone import movement_follow as m
from ._write import emit

CODE = r"""
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cstdint>
#include <unordered_map>
#include <array>
#include <cassert>
using namespace std;
using cost=long long;
constexpr int N=5886,P=46,O=13,Q=9,READ=145,DEN=218;
constexpr cost TGT=14874LL*DEN;
struct row { int qs[Q],w[O]; unsigned long long m; } a[N];
struct S {
    int t; cost w[O];
    cost best()const{return *min_element(w,w+O)*DEN;}
    void add(const row& x){t++;for(int j=0;j<O;j++)w[j]+=x.w[j];}
};
constexpr int LIM=100000;
struct node;
struct edge {
    node *p;
    int low;
    void put(int n, cost c){low=c<=cost(n)*READ? -int(c):n*READ;}
    int value()const;
};
struct node {
    int count,choice;bool active[P];
    edge x[2*P];
    cost fix,low;
    void put(int n, cost c){count=n;choice=-1;fix=c;low=min(c,cost(n)*READ);}
    bool leaf()const{return low==fix;}
};
int edge::value()const {return p?int(p->low): abs(low);}
using key=array<uint64_t,(N+63)/64>;
struct hashkey{
 size_t operator()(const key&k)const{ uint64_t x=0; for(auto s:k)x=x*6364136223846793005ull+s;return x;}
};
unordered_map<key,node,hashkey> states;
int expanded,entries,deep,rounds;
bool refine(edge &slot,int h,int *ids, int n){
    if(!slot.p&&slot.low<=0)return false;
    bool touched=false;
    if(!slot.p){
        key s{};for(int z=0;z<n;z++)s[ids[z]/64]|=1ull<<(ids[z]%64);
        auto it=states.find(s);
        if(it!=states.end()){slot.p=&it->second;return true;}
        if(expanded>=LIM)return false;
        expanded++;entries+=n;deep=max(h,deep);
        S all{}, z[P]{};
        for(int p=0;p<n;p++){
            auto &w=a[ids[p]]; all.add(w);for(int j:w.qs)z[j].add(w);
        }
        auto &u=states[s];slot.p=&u;u.put(n,all.best());
        assert(u.low==slot.low&&u.low<u.fix);
        for(int j=0;j<P;j++)if(z[j].t&&z[j].t<n){
            u.active[j]=true;S &b=z[j];u.x[2*j].put(b.t,b.best());
            for(int k=0;k<O;k++)b.w[k]=all.w[k]-b.w[k];
            u.x[2*j+1].put(n-b.t,b.best());
        }
        touched=true;
    }else{
        auto &u=*slot.p;
        if(u.leaf())return false;
        int pos[N],neg[N],l=0,r=0,j=u.choice;
        for(int p=0;p<n;p++){int id=ids[p];if((a[id].m>>j)&1)pos[l++]=id;else neg[r++]=id;}
        touched=refine(u.x[2*j],h+1,pos,l);
        touched|=refine(u.x[2*j+1],h+1,neg,r);
    }
    auto &u=*slot.p;
    cost low=u.fix;
    for(int j=0;j<P;j++)if(u.active[j]){
        cost v=u.x[2*j].value()+u.x[2*j+1].value()+cost(n)*READ;
        if(v<low){low=v;u.choice=j;}
    }
    assert(low>=u.low&&low<=n*READ*P);touched|=low>u.low;u.low=low;
    return touched;
}
void print(edge &s){
    if(!s.p){printf(" %d",s.low);return;}
    auto &u=*s.p;if(u.leaf()){printf(" s%d/%lld",u.count,u.fix/DEN);return;}
    printf(" (%d",u.choice);
    if(u.choice>=0){print(u.x[2*u.choice]);print(u.x[2*u.choice+1]);}printf(")");
}
int main(){
    int ids[N];for(int i=0;i<N;i++){
        ids[i]=i;
        for(auto &j:a[i].qs){if(scanf("%d",&j)!=1)return 1;a[i].m|=1ull<<j;}
        for(auto &j:a[i].w)if(scanf("%d",&j)!=1)return 1;
    }
    edge root{};root.put(N,14922LL*DEN);
    while(root.value()<TGT&&refine(root,1,ids,N))rounds++;
    printf("%d %d %d %d %lld\n",rounds,expanded,entries,deep,root.value()-TGT);
    for(int j=0;j<P;j++)printf("%lld ",root.p->x[2*j].value()+root.p->x[2*j+1].value()+cost(N)*READ-TGT);printf("\n");
    print(root);printf("\n");
}
"""


def solve(X, tmp):
    labels, B, W = m.data(X)
    assert W.shape == (5886, 13) and B.shape == (46, 5886) and np.all(B.sum(0) == 9)
    assert min(W.sum(0)) == 14922 and np.all(
        (W == np.rint(W)) & (W >= 0) & (W <= 1000000)
    )
    src = tmp / "threshold.cpp"
    exe = src.with_suffix("")
    src.write_text(CODE)
    check_output(["g++", "-std=c++17", "-O2", src, "-o", exe])
    tape = tmp / "in"
    np.savetxt(tape, np.column_stack((np.nonzero(B.T)[1].reshape(-1, 9), W)), fmt="%d")
    with tape.open() as f:
        header, certificate, policy = check_output(
            [exe], stdin=f, text=True
        ).splitlines()
    steps, n, hits, h, gap = map(int, header.split())
    margins = list(map(int, certificate.split()))
    assert len(labels) == len(margins) and gap == min(margins) <= 0
    return {
        "steps": steps,
        "expanded": n,
        "entries": hits,
        "max_depth": h,
        "gap": gap,
        "scaled_margins": sorted(zip(margins, labels)),
        "price_upper": str(Fraction(145 * 5886 - gap, 218 * 5886)),
        "order": labels,
        "policy": policy.strip(),
    }


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "leaf"
        m.leaf.compile_source(exe)
        _, menu, pick = m.leaf.prepare(m.prior.read("movement_guard", 61))
        return solve(m.prior.measure(exe, pick, menu), Path(d))


if __name__ == "__main__":
    emit(run)
