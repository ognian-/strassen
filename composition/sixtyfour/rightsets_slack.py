"""One pair over the radius floor. Keep all distinct shortest inspection profiles."""

from collections import Counter
from functools import cache, reduce
from operator import and_
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtytwo.rightsets_announced import lx
from ._write import emit

SEARCH = r"""
#include <unordered_map>
#include <functional>
struct Node{string w;int d,k,bg;};
using Pair=pair<B,bool>;
using Bank=map<Pair,string>;
void search(int i,int j,int h,int q){
  int x=order_[i],y=order_[j],n=2*(j-i+q)-1;
  string A;
  int original[32],goal[32];
  for(int k=0;k<32;k++){
    A+=char(order_[k]);
    original[order_[k]]=goal[order_[k]]=k;
  }
  string D=A;swap(D[i],D[j]);swap(goal[x],goal[y]);
  vector<Node>T{{A,0,0,0}};
  unordered_map<string,int> seen{{A,0}};
  for(int w=0;w<int(T.size());w++){
    auto [p,d,e,bg]=T[w];
    if(d==n)break;
    if(T.size()>600000)break;
    B s=0;
    for(int k=0;k<=min(j+q-1,30);s^=stars[int(p[k++])]){
      if(k<i-q)continue;
      int l=p[k],r=p[k+1];
      int ch=e+int(goal[l]<goal[r]);
      if(ch>q||!legal(s,l,r,h))continue;
      int mb=bg;
      if(l!=x&&r!=x&&l!=y&&r!=y)mb+=original[l]<original[r]?1:-1;
      swap(p[k],p[k+1]);
      if(seen.emplace(p,T.size()).second)T.push_back({p,d+1,ch,mb});
      swap(p[k],p[k+1]);
    }
  }
  if(T.size()>600000||!seen.count(D)){cout<<T.size()<<" 0"<<endl;return;}
  assert(T[seen[D]].d==n);
  map<int,Bank> hist;
  function<Bank&(int)>solve=[&](int w)->Bank&{
    if(hist.count(w))return hist.at(w);
    Bank &res=hist[w];
    if(!w){res[{0,false}]="";return res;}
    auto [p,d,e,bg]=T[w];
    B s=0;
    for(int k=0;k<31;s^=stars[int(p[k++])]){
      if(!legal(s,p[k],p[k+1],h))continue;
      swap(p[k],p[k+1]);
      auto it=seen.find(p);
      if(it!=seen.end()&&T[it->second].d==d-1){
         for(auto &[key,W]:solve(it->second)){
            Pair K={key.first|(bg?(B(1)<<d):B(0)),key.second||k<i||k>=j};
            res.emplace(K,W+char(k));
         }
      }
      swap(p[k],p[k+1]);
    }
    return res;
  };
  auto &M=solve(seen[D]);
  cout<<T.size()<<" "<<hist.size()<<" "<<M.size();
  for(auto &[k,W]:M){
    cout<<" "<<k.first<<" "<<k.second;
    for(int a:W)cout<<" "<<a;
  }
  cout<<endl;
}
int main(){
 for(int &i:order_)cin>>i;
 for(int i=0;i<32;++i){
  cin>>stars[i]>>counts[i];
  for(int j=0;j<counts[i];++j)cin>>moveset[i][j];
 }
 int i,j,h,k;
 while(cin>>i>>j>>h>>k)search(i,j,h,k);
}
"""


def run():
    old = lx.read("rightsets_announced", 62)["rows"]
    bank = {
        (i, j): k
        for i, j, k, h, n in lx.read("rightsets_routes", 61)["controls"]["radii"]
    }
    cases = []
    for i, j, h, _, q, _, _, forced in old:
        if [i, j] == [0, 25]:
            q = 2
        if q - bank.get((i, j), 99) == 1 or (i, j) in ((0, 7), (0, 8)):
            cases.append((i, j, h, q, forced))
    b = lx.Board()
    args = [b.order, *[[u, len(t), *t] for u, t in zip(b.star, b.moves, strict=True)]]
    args.extend(r[:4] for r in cases)
    data = "".join(" ".join(map(str, row)) + "\n" for row in args)
    src = Path(lx.__file__).with_name("rightsets_rail.cpp").read_text()
    prefix = (
        src[: src.index("struct Ball")]
        + src[src.index("B stars") : src.index("bool reach")]
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "hit"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O1", "-march=native", "-o", path],
            text=True,
            input=prefix + SEARCH,
        )
        text = check_output([path], text=True, input=data)
    rows = []
    for (i, j, h, q, f), line in zip(cases, text.splitlines(), strict=True):
        n = 2 * (j - i + q) - 1
        size, kept, *tail = map(int, line.split())
        r = {"pair": [i, j], "fee": h, "length": n, "size": size, "kept": kept}
        rows.append(r)
        if not kept:
            continue
        m, *T = tail
        assert m and len(T) == m * (n + 2)
        W = [T[d : d + n + 2] for d in range(0, len(T), n + 2)]
        D = sorted({w[0] for w in W})
        I = reduce(and_, D)
        if [i, j] != [0, 25]:
            assert I == sum(1 << d for d in f)
        data = [v & ~I for v in D]
        # Proper subsets are shorter. A smaller dominated subset never
        # has to be retained for later comparisons.
        minima = []
        for d in sorted(data, key=int.bit_count):
            if all(t & d != t for t in minima):
                minima.append(d)
        minima.sort()

        @cache
        def hit(S, n=n):
            if not S:
                return []
            a = min(S, key=int.bit_count)
            return min(
                (
                    [d, *hit(tuple(x for x in S if not x >> d & 1))]
                    for d in range(1, n)
                    if a >> d & 1
                ),
                key=len,
            )

        cover = hit(tuple(minima)) if 0 not in minima else []

        def pack(S, k):
            if not k:
                return []
            for t, x in enumerate(S):
                R = pack([z for z in S[t + 1 :] if not z & x], k - 1)
                if R is not None:
                    return [x, *R]
            return None

        disjoint = pack(minima, len(cover))
        extra = [D for D in W if D[1]]
        counts = Counter((ext, (s & ~(s << 1)).bit_count()) for s, ext, *_ in W)
        sample = [next(w for w in W if w[0] == v | I) for v in minima] + extra[:1]
        r.update(
            masks=D,
            profiles=sorted(counts.items()),
            shared=I,
            cover=cover,
            packing=disjoint,
            sample=sample,
        )
    return rows


if __name__ == "__main__":
    emit(run)
