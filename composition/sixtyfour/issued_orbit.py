"""Which two early walks may change? Simultaneous test on all 78 choices."""

from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty.glue import link_paths
from ..sixtytwo.issued_pairs import (
    V,
    additional,
    fixed,
    inspect,
    read,
    signature,
    sphere,
    xors,
)
from ._write import emit


def inverse(R):
    table = {}
    history = []
    for v in R + [1 << i for i in range(16)]:
        bit = 1 << len(table)
        w = v
        while w:
            j = w.bit_length() - 1
            if j in table:
                a, b = table[j]
                w ^= a
                bit ^= b
            else:
                history.append(v)
                table[j] = w, bit
                break
    assert len(history) == 16 and history[: len(R)] == R

    def col(x):
        t = 0
        while x:
            a, b = table[x.bit_length() - 1]
            x ^= a
            t ^= b
        return t

    assert [col(x) for x in history] == [1 << i for i in range(16)]
    return [col(1 << j) for j in range(16)]


def stock():
    G, _, _, _, D, _, _, _, z = sphere()
    W = read("issued_reach", 63)["prefix"]
    R = [signature(t, D) for t in W]
    labels = {
        i: {
            xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
            for a in range(256)
        }
        for i in V
    }
    L = [[labels[i][y & z[i]] for y in R] for i in V]
    H = inspect(G, D, z)[0]
    table = {}
    for h in H:
        for j, y in enumerate(fixed(G, D, z, h)):
            g = signature(y, D)
            m = [j % 2 ^ (j // 2 * (k % 2)) for k in range(14)]
            for k, i in enumerate(h):
                a, b = h[k - 1], h[(k + 1) % 14]
                u = labels[i][g & z[i]]
                for key in [(i, a, b, m[k - 1], m[k]), (i, b, a, m[k], m[k - 1])]:
                    assert table.setdefault(key, u) == u
    out = []
    S = set(V)
    A = {1}
    while True:
        T = A | {r for a in A for b in G[a] & S for r in G[b] & S}
        if T == A:
            break
        A = T
    assert len(A) == 7 and all(not G[i] & T for T in (A, S - A) for i in T)
    out.append(sorted(i - 1 for i in A) + sorted(i - 1 for i in S - A))
    for i in V:
        K = sorted({labels[i][signature(y, D) & z[i]] for y in link_paths(G, i)})
        assert len(K) == 28 and K[0] > 0
        out.append(L[i - 1] + K)
    for i, j in combinations(V, 2):
        if j in G[i]:
            continue
        X = [a ^ (b << 8) for a, b in zip(L[i - 1], L[j - 1], strict=True)]
        out.append([i - 1, j - 1, *inverse(X)])
    assert len(out) == 85
    P = H + additional(G)
    assert len(P) == 360
    for g in P:
        for k, i in enumerate(g):
            out.append(
                [
                    i - 1,
                    *[
                        table[i, g[k - 1], g[(k + 1) % 14], h & 1, h >> 1]
                        for h in range(4)
                    ],
                ]
            )
    return "".join(" ".join(map(str, row)) + "\n" for row in out)


CODE = r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <bit>
#include <iostream>
#include <vector>
#include <cstdint>
using namespace std;
using B=uint64_t;
using Z=__uint128_t;
using Word=array<int,14>;
using Hand=array<int,4>;
int bit(int x,int i){return (x>>i)&1;}
int order[14],orig[14][13],first[14],p,q;
struct Edge{
 int i,j,x[256],y[256];
 int expr(Word &A){return x[A[i]]^y[A[j]];}
} E[70];
vector<Hand> sets[14][5][256];
int dista[14][256],X[28];
void extend(int i,int h,int k,int t,Hand &A){
 sets[i][k][t].push_back(A);
 dista[i][t]=min(dista[i][t],k);
 if(k==4)return;
 for(int u=h;u<28;u++){
   A[k]=X[u];extend(i,u+1,k+1,t^X[u],A);
 }
}
struct Entry{Word W; int index;};
vector<Entry> group[78];
void init(){
 for(int &t:order)cin>>t;
 for(int i=0;i<14;i++){
   for(int &t:orig[i])cin>>t;
   for(int &t:X)cin>>t;
   fill_n(dista[i],256,5);
   Hand A{};
   extend(i,0,0,0,A);
 }
 for(auto &e:E){
   cin>>e.i>>e.j;
   int t[16];for(int &v:t)cin>>v;
   for(int h=1;h<256;h++){
      int j=countr_zero(unsigned(h));
      e.x[h]=e.x[h&(h-1)]^t[j];
      e.y[h]=e.y[h&(h-1)]^t[j+8];
   }
 }
 Z full=(Z(1)<<78)-1;
 Z use[8192]={};
 for(int h=0;h<8192;h++){
   int r=0;
   for(int a=0;a<13;a++)for(int b=a+1;b<13;b++,r++)
      if(bit(h,a)||bit(h,b))use[h]|=Z(1)<<r;
 }
 for(int g=0;g<360;g++){
   int u[14][5];for(auto &row:u)for(int &t:row)cin>>t;
   for(int w=0;w<16384;w++){
      Word A{};
      for(int k=0;k<14;k++)
        A[u[k][0]]^=u[k][1+bit(w,(k+13)%14)+2*bit(w,k)];
      Z hit=full;
      for(auto &e:E){
         int h=e.expr(A);
         if(h<8192){hit&=use[h];if(!hit)break;}
      }
      while(hit){
         int j=B(hit)?countr_zero(B(hit)):64+countr_zero(B(hit>>64));
         group[j].push_back({A,16384*g+w});hit&=hit-1;
      }
   }
 }
}
int reduceQ(int h){return (h>>13)+(bit(h,p)<<3)+(bit(h,q)<<4);}
bool accepts(Edge &e,int x,int y,int a,int b){
 int Q[32];for(int i=0;i<32;i++)Q[i]=min({i,i^x,i^y,i^x^y});
 if(a && b && !Q[reduceQ(e.x[a])])return false;
 for(int k:{2,1,3,4,0}){
    if((!a)!=(k==0)||(!b)!=(k==4))continue;
    auto &S=sets[e.i][k][a], &T=sets[e.j][4-k][b];
    if(T.empty())continue;
    for(auto &I:S){
       B m=1;
       for(int r=0;r<k;r++)m|=B(1)<<Q[reduceQ(e.x[I[r]])];
       if(popcount(m)!=k+1)continue;
       for(auto &J:T){
          B n=m;
          for(int r=0;r<4-k;r++)n|=B(1)<<Q[reduceQ(e.y[J[r]])];
          if(popcount(n)==5)return true;
       }
    }
 }
 return false;
}
// Screen four 64-column chunks together. In one bipartition class
// all costs must be <=2 or at most one cost may be above 1.
using Quad=B __attribute__((vector_size(32)));
struct Low{Quad cheap{},base{};};
inline Quad half(Low** u, int t){
    Quad two=u[0][t].base, one=u[0][t].cheap, loose=~Quad{};
    for(int k=1;k<7;k++){
       auto v=u[k][t];
       loose=one|(loose&v.cheap);
       two&=v.base;
       one&=v.cheap;
    }
    return loose|two;
}
void test(vector<Entry>& A){
 int n=A.size(),m=(n+63)/64;
 cerr<<p<<" "<<q<<" "<<n<<endl;
 if(n>85000){cout<<p<<" "<<q<<" "<<n<<" -1"<<endl;return;}
 vector<Low> M[14][256];
 for(int i=0;i<14;i++){
    first[i]=0;for(int j=0;j<13;j++)if(j!=p && j!=q)first[i]^=orig[i][j];
    for(auto &a:A){
       int b=a.W[i]^first[i];
       auto &Z=M[i][b];if(!Z.empty())continue;
       Z.resize((m+3)/4);
       for(int h=0;h<n;h++){
          int c=dista[i][A[h].W[i]^b];
          auto &s=Z[h/256]; int lane=(h>>6)&3; B x=B(1)<<(h&63);
          if(c<=1)s.cheap[lane]|=x;
          if(c<=2)s.base[lane]|=x;
       }
    }
 }
 B cheap=0,rank=0,done=0,tests=0;
 B misses[70]={};
 vector<int> witnesses;
 for(int a=0;a<n;a++){
   Low* Z[14];
   for(int i=0;i<14;i++)Z[i]=M[order[i]][first[order[i]]^A[a].W[order[i]]].data();
   for(int h=a/256;h<(m+3)/4;h++){
      Quad candidates=half(Z,h)&half(Z+7,h);
      for(int lane=0;lane<4;lane++){
        int t=4*h+lane;
        if(t<a/64||t>=m)continue;
        B u=candidates[lane];
        if(t==a/64)u&=~((B(2)<<(a&63))-1);
        if(t==m-1&&(n&63))u&=(B(1)<<(n&63))-1;
      while(u){
        int b=64*t+countr_zero(u);u&=u-1;
        tests++;
        Word D{},T{};
        for(int i=0;i<14;i++){T[i]=first[i]^A[a].W[i]^A[b].W[i];D[i]=dista[i][T[i]];}
        bool good=true;
        for(auto &e:E)if(D[e.i]+D[e.j]>4){good=false;break;}
        if(!good)continue;
        cheap++;
        for(auto &e:E)if(reduceQ(e.expr(A[a].W)^e.expr(A[b].W))==0){good=false;break;}
        if(!good)continue;
        rank++;
        int i=0;
        for(auto &e:E){
          if(!accepts(e,reduceQ(e.expr(A[a].W)),reduceQ(e.expr(A[b].W)),T[e.i],T[e.j])){
             misses[i]++;good=false;break;
          }
          i++;
        }
        if(good){done++;if(done<=10){witnesses.push_back(A[a].index);witnesses.push_back(A[b].index);}}
      }
      }
   }
 }
 cout<<p<<" "<<q<<" "<<n<<" "<<tests<<" "<<cheap<<" "<<rank<<" "<<done;
 for(auto v:misses)cout<<" "<<v;
 for(auto v:witnesses)cout<<" "<<v;
 cout<<endl;
}
int main(){
 init();
 int r=0;
 for(p=0;p<13;p++)for(q=p+1;q<13;q++)test(group[r++]);
}
"""


def run():
    data = stock()
    with TemporaryDirectory() as d:
        path = Path(d) / "pair"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O3", "-march=native", "-o", path],
            text=True,
            input=CODE,
        )
        text = check_output([path], text=True, input=data)
    answer = []
    for line in text.splitlines():
        p, q, n, vis, *t = map(int, line.split())
        row = {"pair": [p, q], "first": n}
        if vis >= 0:
            s, r, a, *S = t
            row.update(
                visited=vis, cheap=s, rank=r, completed=a, miss=S[:70], sample=S[70:]
            )
            assert sum(S[:70]) + a == r
        answer.append(row)
    control = read("issued_pairs", 62)
    assert len(answer) == 78 and answer[-1]["first"] == control["size"]
    assert answer[-1]["rank"] == control["counts"]["short"]
    assert not control["survivors"] and answer[-1]["completed"] == 0
    return answer


if __name__ == "__main__":
    emit(run)
