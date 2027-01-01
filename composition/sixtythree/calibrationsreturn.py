"""LXIII. Exact min-plus path polygons between sweep prices two and three."""

from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtyone.calibrations import old
from ._write import emit

CPP = r"""
// A point (c,s) charges c+(p-2)s. Keep the lower hull for 0<=p-2<=1.
struct Line { int c,s; };
using Hull=vector<Line>;
inline void prune(Hull &X) {
  if(X.size()<=1)return;
  sort(X.begin(),X.end(),[](Line x,Line y){return x.c!=y.c? x.c<y.c:x.s<y.s;});
  int k=0;
  for(Line z:X) {
    if(k && X[k-1].c+X[k-1].s<=z.c+z.s)continue;
    while(k>1){
      Line x=X[k-2],y=X[k-1];
      if(K(y.c-x.c)*(y.s-z.s)<K(z.c-y.c)*(x.s-y.s))break;
      k--;
    }
    X[k++]=z;
  }
  X.resize(k);
}

void relax(Hull& X,const Hull &Y,const Hull& Z,int b=0,int s=0){
  if(Y.empty()||Z.empty())return;
  for(Line y:Y)for(Line z:Z)X.push_back({y.c+z.c+b+2*s,y.s+z.s+s});
  prune(X);
}

struct Polygon:Stream{
  vector<Hull> all;
  Polygon(int n):Stream(n){all.reserve(n);}
  const Hull& block(int i,int h){
    unsigned key=(unsigned(i)<<16)|unsigned(h);
    auto [p,fresh]=id.try_emplace(key,int(all.size()));
    if(!fresh)return all[p->second];
    Hull best;
    // FORM
      best.push_back({b+2*z,z});
    }
    prune(best);
    all.push_back(move(best));
    return all.back();
  }

  Hull path(int a,int b){
    Hull best;
    if(n>48*b)return best;
    Hull X[49],Y[49];
    X[0]={{0,0}};
    for(int t=0;t<48;t++){
      uint64_t legal=0;
      for(int r=0;r<=t;r++){
        int h=n-(t-r)*a-r*b;
        if(1<=h && h<=b)legal+=choose_[t][r];
      }
      int opening=1+(bit_width(legal?legal-1:0)+4)/5;
      for(int r=0;r<=t;r++){
        if(X[r].empty())continue;
        int i=(t-r)*a+r*b,h=n-i;
        if(h<=b)relax(best,X[r],block(i,h),8,opening);
        for(int s=0;s<2;s++){
          int j=s?b:a;
          if(h>j && h-j<=(47-t)*b)relax(Y[r+s],X[r],block(i,j));
        }
      }
      for(int r=0;r<=t+1;r++){
        swap(X[r],Y[r]);Y[r].clear();
      }
    }
    return best;
  }
};

int main(){
  for(int n=0;n<=48;n++){
    choose_[n][0]=choose_[n][n]=1;
    for(int i=1;i<n;i++)choose_[n][i]=choose_[n-1][i-1]+choose_[n-1][i];
  }
  int m;cin>>m;
  vector<Pair>L(m);
  for(auto &[a,b]:L)cin>>a>>b;
  for(int f=0;f<12;f++){
    int n;cin>>n;
    Polygon P(n);
    for(auto [a,b]:L){
      auto V=P.path(a,b);
      cout<<V.size();
      for(auto x:V)cout<<" "<<x.c<<" "<<x.s;
      cout<<"\n";
    }
  }
}
"""


def polygons(labels):
    base = (
        Path(__file__).parent.parent / "sixtyone/calibrationsweight.cpp"
    ).read_text()
    i, j = base.index("    int term ="), base.index("      for (int l = 0; l < N;")
    form = base[i:j].replace("    Costs best;\n    best.fill(INF);", "")
    source = base[: base.index("  Costs form")] + "};\n" + CPP.replace("// FORM", form)
    pair = list(combinations(old(59, "sharedlengths")["widths"], 2))
    t = [str(len(labels)), *[f"{pair[l][0]} {pair[l][1]}" for l in labels]]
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
    data = []
    for f in range(12):
        row = {}
        for i, k in enumerate(labels):
            h, *v = map(int, words[f * len(labels) + i].split())
            assert h * 2 == len(v)
            row[k] = list(zip(v[::2], v[1::2], strict=True))
        data.append(row)
    return data


def prune(points):
    out = []
    for z in sorted(points):
        if out and sum(out[-1]) <= sum(z):
            continue
        while len(out) > 1:
            a, b = out[-2:]
            if (b[0] - a[0]) * (b[1] - z[1]) < (z[0] - b[0]) * (a[1] - b[1]):
                break
            out.pop()
        out.append(z)
    return out


def frozen(groups, grid):
    def price(S):
        H = [(0, 0)]
        for row in grid:
            E = prune(t for k in S for t in row[k])
            H = prune((a + c, b + d) for a, b in H for c, d in E)
        return H

    return [prune(t for S in P for t in price(S)) for P in groups]


def strict(fronts):
    # Return winning intervals with rational endpoints, keeping isolated equalities apart.
    knots = {Q(0), Q(1)}
    for H in fronts:
        knots.update(Q(b - a, x - y) for (a, x), (b, y) in pairwise(H))
    out = []
    for u, v in pairwise(sorted(knots)):
        rows = [min(H, key=lambda z, z0=(u + v) / 2: z[0] + z0 * z[1]) for H in fronts]
        lo, hi = u, v
        same = True
        for j in range(1, 5):
            pos, slope = (a - b for a, b in zip(rows[j - 1], rows[4], strict=True))
            if slope > 0:
                lo = max(lo, Q(-pos, slope))
            elif slope < 0:
                hi = min(hi, Q(-pos, slope))
            elif pos <= 0:
                same = False
            for k in range(6, 13):
                a, b = [
                    (k - 5) * rows[j - 1][r]
                    + (5 - j) * rows[k - 1][r]
                    - (k - j) * rows[4][r]
                    for r in range(2)
                ]
                if b > 0:
                    lo = max(lo, Q(-a, b))
                elif b < 0:
                    hi = min(hi, Q(-a, b))
                elif a <= 0:
                    same = False
        if same and lo < hi:
            if out and out[-1][1] == lo:
                d = [c + lo * s for c, s in rows]
                if min(d[:4]) > d[4] and all(
                    (k - 5) * d[j - 1] + (5 - j) * d[k - 1] > (k - j) * d[4]
                    for j in range(1, 5)
                    for k in range(6, 13)
                ):
                    out[-1][1] = hi
                    continue
            out.append([lo, hi])
    return [[str(2 + l), str(2 + h)] for l, h in out]


def run():
    oldsets = old(61, "calibrationsweight")["plans"]
    groups = [
        sorted({tuple(sorted(set(r[j][3]))) for _, r, *_ in oldsets}) for j in range(12)
    ]
    keys = sorted({x for P in groups for row in P for x in row})
    grid = polygons(keys)
    H = frozen(groups, grid)
    for k in (0, 1):
        p, _, _, _, rows = old(63, "calibrationsstock")[k]
        assert [min(c + k * s for c, s in X) for X in H] == [
            b + p * s for b, s, *_ in rows
        ]
    print(strict(H), flush=True)
    return {"labels": keys, "groups": groups, "polygons": H, "wins": strict(H)}


if __name__ == "__main__":
    emit(run)
