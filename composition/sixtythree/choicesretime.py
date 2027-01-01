"""Two old appointments may move. Propagate a common family of outsider pairs."""

import itertools
from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyone.choicesrepair import s
from ..sixtytwo.choicesredate import AnyDate, checker, contacts, inputs
from ._write import emit

CPP = r"""
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <iostream>
#include <map>
#include <set>
#include <vector>
#include <cassert>
#include <cstdint>
using namespace std;
using M=__uint128_t;
using Opt=bitset<335>;
M bit(int i){return M(1)<<i;}
int low(M x){return uint64_t(x)?countr_zero(uint64_t(x)):64+countr_zero(uint64_t(x>>64));}
int weight(M x){return popcount(uint64_t(x))+popcount(uint64_t(x>>64));}
struct Table{
 M scope;
 Opt omitted;
 vector<M> good;
};
struct Event{
 int i,k,take,op;
};
int terms,n;
int var[130],dt[130],cost[130];
vector<int> owners[130];
M all,twice;
struct Term{
 bool start,end;
 Opt omitted;
 vector<Event> events;
 M scope=0;
 int fixed[17]{};
 map<vector<int>,Table> saved;
 Table* get(){
   vector<int> key;
   for(Event e:events)if(e.i>=0)key.push_back(fixed[dt[e.i]]);
   auto [p,created]=saved.try_emplace(key);
   if(!created)return &p->second;
   Table& v=p->second;
   v.scope=scope;v.omitted=omitted;
   auto list=events;
   // Keep old order within a gap even for entries which would be
   // dropped by a changed appointment. This makes the key sufficient.
   for(Event& e:list)e.k=e.i>=0?2*fixed[dt[e.i]]:2*fixed[e.k]+1;
   stable_sort(list.begin(),list.end(),[](auto a,auto b){return a.k<b.k;});
   for(M t=scope;;t=(t-1)&scope){
     bool h=start,ok=true;
     int owed=0;
     for(Event e:list){
       if(e.i>=0&&!(bit(var[e.i])&t))continue;
       if(h!=e.take){ok=false;break;}
       if(e.op==1)owed++;
       if(e.op==2&&!owed){ok=false;break;}
       if(e.op==2)owed--;
       if(e.op==3&&owed){ok=false;break;}
       h=!h;
     }
     if(ok&&h==end&&!owed)v.good.push_back(t);
     if(!t)break;
   }
   return &v;
 }
} T[160];
Table* tab[170];
long long visited,raw;
set<M> results[335];
void solve(M yes,M no,M pending,Opt possible){
 if(++visited>5000000)throw 1;
 while(pending){
   M b=pending&-pending;pending^=b;
   for(int t:owners[low(b)]){
     Table& v=*tab[t];
     if((possible&~v.omitted).none())continue;
     M x=yes&v.scope,z=no&v.scope;
     bool ok=false;
     M must=v.scope,may=0;
     for(M f:v.good)if((f&x)==x&&!(f&z)){
        ok=true;must&=f;may|=f;
        if(must==x&&may==(v.scope^z))break;
     }
     if(ok&&must==x&&may==(v.scope^z))continue;
     if(!ok){possible&=v.omitted;if(possible.none())return;continue;}
     if((possible&v.omitted).any()){
        solve(yes,no,pending|b,possible&v.omitted);
        possible&=~v.omitted;
     }
     pending|=(must&~x)|((v.scope^may)&~z);
     yes|=must;no|=v.scope^may;
   }
 }
 if(weight(yes)+weight(yes&twice)>124)return;
 M left=all^(yes|no);
 if(left){
   M b=left&-left;
   solve(yes|b,no,b,possible);
   solve(yes,no|b,b,possible);
   return;
 }
 for(int j=0;j<335;j++)if(possible[j]){raw++;results[j].insert(yes);}
}
int main(){
 cin>>terms>>n;
 for(int i=0;i<130;i++){
   cin>>var[i]>>dt[i];
   all|=bit(var[i]);
   if(++cost[var[i]]==2)twice|=bit(var[i]);
 }
 for(int t=0;t<terms;t++){
   Term& x=T[t];int z,e;cin>>x.start>>x.end>>z>>e;
   while(z--){int q;cin>>q;x.omitted.set(q);}
   while(e--){
     Event a;cin>>a.i>>a.k>>a.take>>a.op;
     x.events.push_back(a);
     if(a.i>=0)x.scope|=bit(var[a.i]);
     else for(int k=a.k+1;k<=16;k++)x.fixed[k]++;
   }
   for(M r=x.scope;r;r&=r-1)owners[low(r)].push_back(t);
   tab[t]=x.get();
 }
 Table balance{};
 for(int t=0;t<n;t++)if(cost[t]==1){owners[t].push_back(terms);balance.scope|=bit(t);}
 for(M r=balance.scope;;r=(r-1)&balance.scope){
   int v=0;
   for(int i=0;i<130;i++)if(r&bit(var[i])){
     int sign=0;for(int t:owners[var[i]])if(t!=terms)
       for(Event e:T[t].events)if(e.i==i&&(e.op==1||e.op==2))sign=e.op==1?1:-1;
     assert(sign);v+=sign;
   }
   if(!v)balance.good.push_back(r);
   if(!r)break;
 }
 tab[terms]=&balance;
 int variations;
 cin>>variations;
 for(int r=0;r<variations;r++){
   int i,j,x,y;cin>>i>>x>>j>>y;
   M use=bit(var[0])|bit(var[i])|bit(var[j]),forbid=0;
   int u=dt[i],v=dt[j];dt[i]=x;dt[j]=y;
   for(int k=0;k<130;k++){
     if((k-i)*(dt[k]-x)<0||(k-j)*(dt[k]-y)<0)forbid|=bit(var[k]);
   }
   if(!(use&forbid)){
     vector<pair<int,Table*>> reset;
     for(int z:{i,j})for(int t:owners[var[z]])if(t!=terms){
        reset.emplace_back(t,tab[t]);tab[t]=T[t].get();
     }
     solve(use,forbid,use|forbid,~Opt());
     reverse(reset.begin(),reset.end());
     for(auto [t,q]:reset)tab[t]=q;
   }
   dt[i]=u;dt[j]=v;
 }
 cout<<visited<<" "<<raw<<"\n";
 for(int i=0;i<335;i++)for(auto y:results[i])cout<<i<<" "<<uint64_t(y)<<" "<<uint64_t(y>>64)<<"\n";
}
"""


def shifts(paid, T):
    choices = []
    for i, (date, *w) in enumerate(paid):
        if not i:
            continue
        L = [1, *[k + 1 for k in range(1, 16) if set(w[1:]) & set(T[k][1:])], 17]
        for lo, r in itertools.pairwise(L):
            choices.append((i, date, lo, r - 1, min(max(date, lo), r - 1)))
    yield 0, 1, 0, 1
    for i, d, lo, hi, x in choices:
        if x != d:
            yield 0, 1, i, x
    for i, d, lo, hi, x in choices:
        for j, g, u, v, y in choices:
            if j <= i or lo > v:
                continue
            if x <= y:
                if x == d or y == g:
                    continue
                a, b = x, y
            elif x <= v:
                a = b = x
            else:
                assert lo <= y
                a = b = y
            yield i, a, j, b


def run():
    data = inputs()
    P, L, paid, V, old, proof = data
    I, _protected, T = P
    counts = Counter(V)
    assert Counter(counts.values()) == {2: 63, 4: 1}
    pair = list(contacts(L, old))
    assert len(pair) == 335
    labels = {}
    compact = [
        labels.setdefault((v, k if counts[v] > 2 else -1), len(labels))
        for k, v in enumerate(V)
    ]
    moved = list(shifts(paid, T))
    lines = [[len(old), len(labels)], *[[i, d] for i, (d, *_) in zip(compact, paid)]]
    for t in sorted(old):
        skip = [k for k, (a, b) in enumerate(pair) if t in L[a] + L[b]]
        events = []
        for i, (d, *op) in enumerate(paid):
            if t not in op[1:]:
                continue
            take = t in s.sides(op)[0]
            role = (1 if t == op[-1] else 3) if op[0] == 2 else (2 if t == op[1] else 0)
            events.append([i, d, int(take), role])
        for k, r in enumerate(T):
            if t in r[1:]:
                events.append([-1, k, int(t in s.sides(r)[0]), 0])
        lines.append(
            [int(t in I), int(t in proof["terminal"]), len(skip), len(events), *skip]
        )
        lines.extend(events)
    lines.extend([[len(moved)], *moved])
    with TemporaryDirectory() as d:
        path = Path(d) / "retime"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O3", "-", "-o", str(path)],
            input=CPP,
            text=True,
        )
        s0 = check_output(
            [str(path)],
            input="".join(" ".join(map(str, row)) + "\n" for row in lines),
            text=True,
        )
    stats, *values = [list(map(int, l.split())) for l in s0.splitlines()]
    check = checker((P, L, [[AnyDate(), *q] for k, *q in paid], V, old, proof))
    print(len(moved), stats, len(values), flush=True)
    hist = Counter()
    for idx, lo, hi in values:
        w = lo + (hi << 64)
        selected = sum(1 << i for i, j in enumerate(compact) if (w >> j) & 1)
        n, z, passable = check(*pair[idx], selected, True)
        hist[idx, "candidates"] += 1
        hist[idx, "visits"] += n
        hist[idx, "prefix"] = max(hist[idx, "prefix"], z)
        assert not passable
    return {
        "changes": len(moved),
        "counts": stats,
        "records": len(values),
        "pairs": [
            [i, a, b, hist[i, "candidates"], hist[i, "visits"], hist[i, "prefix"]]
            for i, (a, b) in enumerate(pair)
        ],
    }


if __name__ == "__main__":
    emit(run)
