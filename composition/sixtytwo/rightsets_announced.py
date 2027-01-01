"""Inspections on shortest whole-block paths. No waiting or free exchanges."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty import rightsets_matrix as lx
from ._write import emit

SEARCH = r"""
#include <unordered_map>
#include <bitset>
struct Node{
 string P;
 int d;
 int excess;
 int bg;
 bitset<96> possible;
};
void dates(int a,int b,int h,int cap){
 int x=order_[a],y=order_[b],m=2*(b-a)-1;
 string S;
 int rank[32],goal[32];
 for(int i=0;i<32;i++){
   S+=char(order_[i]);
   goal[order_[i]]=rank[order_[i]]=i;
 }
 string D=S;
 swap(D[a],D[b]);
 swap(goal[x],goal[y]);
 // Each descent of distance to the target is free in the slack budget.
 for(int k=0;k<=cap;k++){
  vector<Node> q{{S,0,0,0,1}};
  unordered_map<string,int> seen{{S,0}};
  for(int l=0;l<int(q.size());l++){
    auto [p,d,e,bg,mask]=q[l];
    if(p==D){
        cout<<k<<" "<<d<<" "<<q.size()<<" "<<mask<<endl;
        return;
    }
    if(l>=110000){
        cout<<-1<<" "<<k<<" "<<l<<" 0"<<endl;
        return;
    }
    B s=0;
    for(int j=0;j<=min(30,b+k-1);s^=stars[int(p[j++])]){
        if(j<a-k)continue;
        int u=p[j],v=p[j+1];
        int ne=e+int(goal[u]<goal[v]);
        if(ne>k||!legal(s,u,v,h))continue;
        int nb=bg;
        if(u!=x&&v!=x&&u!=y&&v!=y)nb+=rank[u]<rank[v]?1:-1;
        auto z=mask;
        if(!nb)z.set(d+1);
        swap(p[j],p[j+1]);
        auto [it,ok]=seen.emplace(p,q.size());
        if(ok)q.push_back({p,d+1,ne,nb,z});
        else if(q[it->second].d==d+1)q[it->second].possible|=z;
        swap(p[j],p[j+1]);
    }
  }
 }
 cout<<-1<<" "<<cap+1<<" 0 0"<<endl;
}
int main(){
 for(int &i:order_)cin>>i;
 for(int i=0;i<32;++i){
  cin>>stars[i]>>counts[i];
  for(int j=0;j<counts[i];++j)cin>>moveset[i][j];
 }
 int i,j,h,k;
 while(cin>>i>>j>>h>>k)dates(i,j,h,k);
}
"""


def run():
    old = lx.read("rightsets_routes", 61)
    b = lx.Board()
    first = old["controls"]["radii"]
    rows = [(i, j, h, w) for i, j, z, h, w in first]
    data = lx.read("gocstepmatrix", 59)["pairs"]["rows"]
    for i, j, h, *_, L, t in data:
        if L == h or j == i + 1:
            rows.append((i, j, h, 2 * (j - i) - 1))
    for r in old["resolved"]:
        i, j, h = r["i"], r["j"], r["h"]
        rows.append((i, j, h, len(r["moves"])))
    assert len(rows) == len({(i, j) for i, j, h, w in rows}) == 496
    args = [b.order, *[[u, len(t), *t] for u, t in zip(b.star, b.moves, strict=True)]]
    args.extend(
        [i, j, h, min(4 if len_ <= 25 else 2, (len_ + 1) // 2 - j + i)]
        for i, j, h, len_ in rows
    )
    # Large labels cannot improve the radius lower bounds. Do not spend
    # a search on those already exceeding this pilot's maximum overhead.
    for arg, r in zip(args[-36:], old["resolved"], strict=True):
        if r["k"] > arg[-1]:
            arg[-1] = -1
    src = Path(lx.__file__).with_name("rightsets_rail.cpp").read_text()
    prefix = (
        src[: src.index("struct Ball")]
        + src[src.index("B stars") : src.index("bool reach")]
    )
    body = "".join(" ".join(map(str, row)) + "\n" for row in args)
    with TemporaryDirectory() as d:
        path = Path(d) / "inspect"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O2", "-march=native", "-o", path],
            text=True,
            input=prefix + SEARCH,
        )
        text = check_output([path], text=True, input=body)
    results = []
    hist = Counter()
    for (i, j, h, w), line in zip(rows, text.splitlines(), strict=True):
        q, n, s, bits = line.split()
        q, n, s = int(q), int(n), int(s)
        if q >= 0:
            assert n == 2 * (j - i + q) - 1 <= w
        forced = [t for t, v in enumerate(bits[::-1]) if v == "0" and t < n and q >= 0]
        hist[q, bool(forced)] += 1
        results.append([i, j, h, w, q, n, s, forced])
    return {"rows": results, "counts": sorted(hist.items())}


if __name__ == "__main__":
    emit(run)
