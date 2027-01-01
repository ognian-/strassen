"""LXIV. Complete 2–4 support polygons, exact unrestricted menu prices with cohort witnesses."""

from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone.calibrations import old
from ..sixtythree.calibrationsreturn import CPP as PATHS
from ..sixtythree.calibrationsreturn import strict
from ._write import emit

STOCK = r"""
using Grid=array<Hull,12>;
constexpr unsigned L=4096;
using Level=array<Hull,L>;
Level T[13],G;
vector<Grid> M;

inline int right(Line u){return u.c+2*u.s;}
inline bool beaten(const Hull &H,int a,int b){
  if(H.empty()||H.front().c>a||right(H.back())>b)return false;
  for(Line z:H)if(z.c<=a&&right(z)<=b)return true;
  return false;
}

void cohorts(){
  // Lower bound the cost of each subset by its chord. Form an actual
  // point sum only for a subset which might require a new line.
  for(auto &X:M){
    int lo[L]={},hi[L]={};
    for(int s=1;s<int(L);s++){
      int j=countr_zero(unsigned(s)),u=s&(s-1);
      auto &Y=X[j];
      if(Y.empty()||lo[u]<0){lo[s]=-1;continue;}
      lo[s]=lo[u]+Y.front().c;
      hi[s]=hi[u]+right(Y.back());
      if(beaten(G[s],lo[s],hi[s]))continue;
      Hull H={{0,0}},B;
      for(int v=s;v;v&=v-1){
        B.clear();
        relax(B,H,X[countr_zero(unsigned(v))]);
        H.swap(B);
      }
      G[s].insert(G[s].end(),H.begin(),H.end());
      prune(G[s]);
    }
  }
}

Line best(const Hull& X,K a,K b){
  assert(!X.empty());
  Line m=X.front();
  for(Line x:X)if(x.c*b+x.s*a<m.c*b+m.s*a)m=x;
  return m;
}

void show(int j,Line t,K a,K b){
  array<int,12> pick{};
  Line cost={0,0};
  int s=L-1;
  for(int q=j;s;q--){
    int w=0;
    for(int v=s&(s-1);;v=(v-1)&(s&(s-1))){
      auto &B=T[q-1][v];
      if(!B.empty()){
        Line x=best(G[s^v],a,b),y=best(B,a,b);
        if(t.c==x.c+y.c&&t.s==x.s+y.s){
          w=s^v;
          t=y;
          bool found=false;
          for(int k=0;k<int(M.size());k++){
            int c=0,u=0;
            for(int r=w;r;r&=r-1){
              int i=countr_zero(unsigned(r));
              auto &Y=M[k][i];
              if(Y.empty()){c=-1;break;}
              auto z=best(Y,a,b);
              c+=z.c;u+=z.s;pick[i]=k;
            }
            if(c==x.c&&u==x.s){
              cost.c+=c;cost.s+=u;found=true;break;
            }
          }
          assert(found);
          break;
        }
      }
      if(!v)break;
    }
    assert(q&&w);
    s^=w;
  }
  cout<<j<<" "<<cost.c<<" "<<cost.s;
  for(int k:pick)cout<<" "<<k;
  cout<<"\n";
}

void menus(){
  T[0][0]={{0,0}};
  for(int j=1;j<=12;j++){
    T[j][0]={{0,0}};
    for(int s=1;s<int(L);s++){
      Hull &H=T[j][s];
      int rest=s&(s-1);
      for(int v=rest;;v=(v-1)&rest){
        auto &X=G[s^v],&Y=T[j-1][v];
        if(!Y.empty()&&!beaten(H,X.front().c+Y.front().c,right(X.back())+right(Y.back())))
          relax(H,X,Y);
        if(!v)break;
      }
    }
    auto &W=T[j][L-1];
    // Choose a parameter strictly inside each support interval
    // using the mediant of its two endpoints.
    int u=0,v=1;
    for(int r=0;r<int(W.size());r++){
      int a=2,b=1;
      if(r+1<int(W.size()))a=W[r+1].c-W[r].c,b=W[r].s-W[r+1].s;
      show(j,W[r],u+a,v+b);
      u=a;v=b;
    }
  }
}

int main(){
  for(int i=0;i<=48;i++){
    choose_[i][0]=choose_[i][i]=1;
    for(int j=1;j<i;j++)choose_[i][j]=choose_[i-1][j]+choose_[i-1][j-1];
  }
  int m;cin>>m;
  vector<Pair>L(m);
  M.resize(m);
  for(auto &[a,b]:L)cin>>a>>b;
  for(int f=0;f<12;f++){
    int n;cin>>n;
    Polygon P(n);
    for(int k=0;k<m;k++)M[k][f]=P.path(L[k][0],L[k][1]);
    cerr<<"file "<<f<<" "<<P.id.size()<<"\n";
  }
  cohorts();
  menus();
}
"""


def graph():
    base = (
        Path(__file__).parent.parent / "sixtyone/calibrationsweight.cpp"
    ).read_text()
    i, j = base.index("    int term ="), base.index("      for (int l = 0; l < N;")
    form = base[i:j].replace("    Costs best;\n    best.fill(INF);", "")
    paths = (
        PATHS[: PATHS.index("int main")]
        .replace("// FORM", form)
        .replace("X[k-1].c+X[k-1].s<=z.c+z.s", "X[k-1].c+2*X[k-1].s<=z.c+2*z.s")
    )
    assert "2*z.s" in paths
    source = base[: base.index("  Costs form")] + "};\n" + paths + STOCK
    pairs = list(combinations(old(59, "sharedlengths")["widths"], 2))
    t = [str(len(pairs)), *[f"{a} {b}" for a, b in pairs]]
    for _, _, n, X, _ in old(54, "pascaldata"):
        A = np.frombuffer(bytes.fromhex(X), dtype="<i2")
        t.extend([str(n), " ".join(map(str, A.tolist()))])
    with TemporaryDirectory() as d:
        path = Path(d) / "w"
        check_output(
            ["g++", "-x", "c++", "-std=c++20", "-O2", "-march=native", "-o", path, "-"],
            input=source,
            text=True,
        )
        words = check_output([path], text=True, input="\n".join(t) + "\n").splitlines()
    out = [[] for _ in range(12)]
    for row in words:
        j, c, s, *w = map(int, row.split())
        assert len(w) == 12 and len(set(w)) <= j and (c - 2 * s) % 4 == 0
        out[j - 1].append([c, s, w])
    return out


def run():
    T = graph()
    for p, _, _, U, _ in old(63, "calibrationsstock")[:3]:
        assert [min(c + (p - 2) * s for c, s, _ in X) for X in T] == [
            b + p * s for b, s, _ in U
        ]
    intervals = strict([[(c, 2 * s) for c, s, _ in X] for X in T])
    wins = [[str(2 * Q(t) - 2) for t in I] for I in intervals]
    print([len(x) for x in T], wins, flush=True)
    return {"fronts": T, "wins": wins}


if __name__ == "__main__":
    emit(run)
