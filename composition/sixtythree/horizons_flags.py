"""Certify a fee boundary by pruning assignments of clean cells."""

import subprocess
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path

from ..sixtyone import horizons_envelope as E
from ..sixtytwo.horizons_flags import arm
from ._write import emit

PROGRAM = r"""
#include <algorithm>
#include <array>
#include <cstdio>
#include <vector>
#include <bit>
using namespace std;
using C=long long;
constexpr int K=6;
using Cost=array<C,K>;
int num[K],den[K];
C bound[K];
struct Row {int c,w,x[5],bad;};
using S=vector<Row>;
struct Sum {
   int w[2][256]={},bad=0;
   void put(Row r){
      (r.c<8?w[0]:w[1])[1<<(r.c&7)]+=r.w;
      if(r.bad)bad|=1<<r.c;
   }
   void init(){
      for(auto& t:w)for(int j=1;j<256;j++)t[j]=t[j&-j]+t[j&(j-1)];
   }
   int operator()(int z){return w[0][z&255]+w[1][z>>8];}
};
S split(const S& r,int k,int side){
    S q;for(auto a:r)if(((k%7+1)>>a.x[k/7]&1)==side)q.push_back(a);
    return q;
}
vector<int> masks;
using Menu=vector<Cost>;
template<int level> Menu solve(const S& r){
    Sum all;
    Sum types[5][4];
    for(auto a:r){
       all.put(a);
       if(level==1)for(int j=0;j<5;j++)types[j][a.x[j]].put(a);
    }
    all.init();
    Menu out(masks.size());
    if(!all.bad)return out;
    if(level==1)for(auto& t:types)for(auto& z:t)z.init();
    vector<int> mass(masks.size());
    for(int h=0;h<(int)masks.size();h++){
       int z=masks[h];
       if(!(all.bad&z))continue;
       int w=mass[h]=all(z);
       int pay=w;
       if(level==1)for(auto& t:types){
           int u=0;
           for(auto& a:t)if(a.bad&z)u+=a(z);
           pay=min(pay,u);
       }
       for(int l=0;l<K;l++)out[h][l]=min(C(w)*den[l],C(w)*num[l]+C(pay)*den[l]);
    }
    if constexpr(level>1)for(int j=0;j<35;j++){
       auto p=split(r,j,0),q=split(r,j,1);
       if(p.empty()||q.empty())continue;
       auto a=solve<level-1>(p),b=solve<level-1>(q);
       for(int h=0;h<(int)masks.size();h++){
          for(int l=0;l<K;l++)out[h][l]=min(out[h][l],a[h][l]+b[h][l]+C(mass[h])*num[l]);
       }
    }
    return out;
}
int main(){
   for(int l=0;l<K;l++)scanf("%d%d%lld",&num[l],&den[l],&bound[l]);
   for(int i=0;i<3;i++){
      int n;scanf("%d",&n);S r(n);int full=0,pop[16]={};
      for(auto& a:r){
         scanf("%d%d%d",&a.c,&a.w,&a.bad);
         pop[a.c]+=a.w;if(a.bad)full|=1<<a.c;
         for(auto& j:a.x)scanf("%d",&j);
      }
      vector<int> keep;int dirty=full;
      for(int m=full;m;m=(m-1)&full)if(m>(m^full))keep.push_back(m);
      for(;;){
         masks.clear();
         for(int z:keep){masks.push_back(z);masks.push_back(full^z);}
         auto tree=solve<3>(r);
         Cost best;best.fill(1LL<<60);
         array<int,K> wit{};
         for(int j=0;j<(int)masks.size();j+=2){
             for(int l=0;l<K;l++){
                 C price=tree[j][l]+tree[j+1][l];
                 if(price<best[l]){best[l]=price;wit[l]=masks[j];}
             }
         }
         printf("%d %d %d",i,full,int(keep.size()));
         for(int l=0;l<K;l++)printf(" %lld %d",best[l],wit[l]);
         puts("");fflush(stdout);
         if(full==65535)break;
         // Even deleting every clean cell gives a valid optimistic bill.
         int bit=0,heavy=-1,rest=0;
         for(int k=0;k<16;k++)if(!((full>>k)&1)){
             rest+=pop[k];
             if(pop[k]>heavy){heavy=pop[k];bit=1<<k;}
         }
         keep.clear();
         for(int j=0;j<(int)masks.size();j+=2){
             bool win=false;
             int forced=((masks[j]&dirty)&&(masks[j+1]&dirty))?rest:0;
             for(int l=0;l<K;l++)win|=tree[j][l]+tree[j+1][l]+C(forced)*num[l]<bound[l];
             if(win){keep.push_back(masks[j]);keep.push_back(masks[j]|bit);}
         }
         full|=bit;
         if(keep.empty())break;
      }
   }
}
"""


def optimistic(terms):
    from collections import defaultdict
    from functools import lru_cache

    import numpy as np

    data = E.old(56, "rankflag")["masses"]

    @lru_cache(None)
    def rows(S):
        return [(v, w) for v, w in data if all(v[j] for j in S)]

    @lru_cache(None)
    def arrive(S):
        return min((arrive(S - {j}) + E.weight(rows(S - {j})) for j in S), default=0)

    @lru_cache(None)
    def free(S):
        # Grant an entire rank for free on every pass, including old ones.
        out = defaultdict(list)
        for v, w in rows(S):
            out[sum(v[j] << (3 * j) for j in S)].append((v, w))
        cost = {u: 0 for u in out}
        now = {
            u: E.weight(q)
            for u, q in out.items()
            if not E.pure(q) and any(all(v) for v, w in q)
        }
        if not now:
            return cost
        later = []
        for j in set(range(7)) - S:
            D = Counter()
            for u, m in free(S | {j}).items():
                D[u & ~(7 << (3 * j))] += m
            later.append(D)
        for u, w in now.items():
            cost[u] = w + min(a[u] for a in later)
        return cost

    openings = []
    for A, T, _ in E.old(58, "horizons")["flags"]["relaxed"]:
        S = frozenset(i - 1 for i in A)
        if S in (frozenset(E.FIVE), frozenset(E.FOUR)):
            continue
        u = E.BASE - arrive(S) - sum(free(S).values())
        w = E.weight(rows(S))
        assert u * E.M < 10289 * w
        openings.append([A, T, u, w])

    E.direct(data)
    V = defaultdict(list)
    for x, w in E.group(data, E.FOUR):
        V[tuple(x[i] for i in E.FOUR)].append((x, w))
    g = np.zeros((4, 4, 16, 4), dtype=np.int64)
    for s, q in V.items():
        i = 4 * (s[0] - 1) + s[1] - 1
        u = E.weight(q)
        c = int(E.pure(q))
        b = [E.weight(E.group(q, [j])) for j in E.LATER]
        vals = [
            sum(
                w
                for x, w in E.group(q, (j,))
                if all(all(z) or z[j] != x[j] for z, _ in E.group(q, (j,)))
            )
            for j in E.LATER
        ]
        assert len(set(b)) == len(set(vals)) == 1 and vals[0] == c * u
        for h, j in enumerate(s):
            g[h, j - 1, i] += [u, b[0], u * c, 1 - c]

    def sums(g):
        M = np.zeros((4, 65536), dtype=np.int64)
        for i in range(16):
            M[:, 2**i : 2 ** (i + 1)] = M[:, : 2**i] + g[i, :, None]
        return M

    M = sums(g[0].sum(0))

    def est(A, p, t):
        a, d, h, r = A
        return np.maximum(np.maximum(2 * h * t - (r > 0) * p * a, h * t - p * d), 0)

    out = []
    for p, t, price in terms:
        a, d, h, r = M
        limit = (t * E.M - price) * 555633
        gain = est(M, p, t)
        first = int(max(gain + gain[::-1]))
        if first * E.M >= limit:
            gain = np.maximum(2 * h * t * (r == 0), h * t - p * d)
            for i in range(4):
                for m in range(1, 8):
                    N = sums(g[i, [j for j in range(4) if (m >> j) & 1]].sum(0))
                    gain = np.maximum(gain, est(N, p, t) + est(M - N, p, t) - p * a)
        second = int(max(gain + gain[::-1]))
        assert second * E.M < limit
        out.append([p, t, first, second, limit])
    return {"free": openings, "four": out}


def run():
    data = E.old(56, "rankflag")["masses"]
    rows = E.old(62, "horizons_flags")["lines"]
    B = sorted({Fraction(line[0]) for line in rows})
    bounds = [min(v[5] * b.numerator + v[6] * b.denominator for v in rows) for b in B]
    assert len(B) == 6
    args = [(b.numerator, b.denominator, c) for b, c in zip(B, bounds, strict=True)]
    for A, T in E.ARMS[:3]:
        W = E.group(data, A)
        args.append((len(W),))
        for v, w in W:
            cell = 4 * (v[T[0] - 1] - 1) + v[T[1] - 1] - 1
            args.append((cell, w, int(not all(v)), *(j - 1 for j in v[:5])))
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "probe"
        subprocess.run(
            ["g++", "-std=c++20", "-xc++", "-O2", "-", "-o", str(path)],
            check=True,
            text=True,
            input=PROGRAM,
        )
        result = subprocess.run(
            [str(path)],
            check=True,
            text=True,
            input="".join(" ".join(map(str, row)) + "\n" for row in args),
            stdout=subprocess.PIPE,
        )
    tables = [list(map(int, r.split())) for r in result.stdout.splitlines()]
    fixes = []
    for i, full, size, *points in tables:
        if full != 65535:
            continue
        masks = sorted(
            {
                h
                for b, v, h in zip(bounds, points[::2], points[1::2], strict=True)
                if v < b
            }
        )
        if masks:
            recipes = arm(data, i, {"hull": [[0, E.M, h] for h in masks]})
            for b, c, v in zip(B, bounds, points[::2], strict=True):
                if v < c:
                    assert (
                        min(x * b.numerator + y * b.denominator for x, y, t in recipes)
                        == v
                    )
            fixes.append([i, masks, recipes])
    return {
        "tariffs": args[:6],
        "tables": tables,
        "repairs": fixes,
        "optimistic": optimistic(args[:6]),
    }


if __name__ == "__main__":
    emit(run)
