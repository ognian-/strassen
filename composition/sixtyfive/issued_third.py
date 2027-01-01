"""One arbitrary projected outer walk after either member of a released pair."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixtyfour.issued_orbit import read, stock
from ._write import emit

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
using Word=array<int,14>;
using Hand=array<int,4>;
int bit(int x,int i){return (x>>i)&1;}
int orig[14][13],X[28];
vector<Hand> sets[14][5][256];
int dista[14][256];
void extend(int i,int h,int k,int t,Hand &A){
 sets[i][k][t].push_back(A);
 dista[i][t]=min(dista[i][t],k);
 if(k==4)return;
 for(int u=h;u<28;u++){
   A[k]=X[u];extend(i,u+1,k+1,t^X[u],A);
 }
}
int trial=0,first[14];
struct Edge{
 int i,j,x[256],y[256],tags[65536];
 void init(Word *W,int r){
    int row[16]={};
    for(int k=0;k<13;k++)if(k!=r){
        int v=W[k][i]^(W[k][j]<<8);
        while(v){
            int h=countr_zero(unsigned(v));
            if(!row[h]){row[h]=v;break;}
            v^=row[h];
        }
        assert(v);
    }
    int g[16],p=0;
    for(int k=0;k<16;k++)if(!row[k])g[k]=1<<(p++);
    assert(p==4);
    for(int k=15;k>=0;k--)if(row[k]){
        int v=0;
        for(int j=k+1;j<16;j++)if(bit(row[k],j))v^=g[j];
        g[k]=v;
    }
    for(int k=1;k<256;k++){
        int b=countr_zero(unsigned(k));
        x[k]=x[k&(k-1)]^g[b];y[k]=y[k&(k-1)]^g[b+8];
    }
    for(int k=0;k<13;k++)assert((x[W[k][i]]==y[W[k][j]])==(k!=r));
 }
 bool compute(int c,int d){
    int z=x[c]^y[d];if(!z)return false;
    int a=first[i]^c,b=first[j]^d;
    if(dista[i][a]+dista[j][b]>4)return false;
    if(a && b && (x[a]==0||x[a]==z))return false;
    for(int k:{2,1,3,4,0}){
       if((!a)!=(k==0)||(!b)!=(k==4))continue;
       auto &S=sets[i][k][a], &T=sets[j][4-k][b];
       if(T.empty())continue;
       for(auto &I:S){
           unsigned m=1|(1<<z);
           for(int r=0;r<k;r++){
               int h=x[I[r]];m|=(1<<h)|(1<<(h^z));
           }
           if(popcount(m)!=2*(k+1))continue;
           for(auto &J:T){
               unsigned n=m;
               for(int r=0;r<4-k;r++){
                   int h=y[J[r]];n|=(1<<h)|(1<<(h^z));
               }
               if(popcount(n)==10)return true;
           }
       }
    }
    return false;
 }
 bool ok(Word &W){
   int a=W[i],b=W[j];int &t=tags[256*a+b];
   if(abs(t)!=trial)t=compute(a,b)?trial:-trial;
   return t>0;
 }
} E[70];
struct Idea{
 int u[14][5];
 vector<Edge*> test[15];
 void read(){
   int order[14]={};
   for(int k=0;k<14;k++){
      for(int &v:u[k])cin>>v;
      order[u[k][0]]=k+1;
   }
   for(auto &e:E)test[max(order[e.i],order[e.j])].push_back(&e);
 }
 void step(Word &A,int k,int h){A[u[k][0]]^=u[k][h+1];}
 Word eval(int v){
    Word A{};
    for(int k=0;k<14;k++)step(A,k,bit(v,(k+13)%14)+2*bit(v,k));
    return A;
 }
 B count,visits;
 vector<int> ans;
 void dfs(Word &A,int k,int s,int last){
   visits++;
   for(auto e:test[k])if(!e->ok(A))return;
   if(k==14){
     count++;ans.push_back(s);return;
   }
   int q=k==13?bit(s,13):0;
   for(int b=q;b<=(k==13?q:1);b++){
      int x=last+2*b;
      step(A,k,x);dfs(A,k+1,s|(b<<k),b);step(A,k,x);
   }
 }
} G[360];

int main(){
 int dummy;
 for(int k=0;k<14;k++)cin>>dummy;
 for(int k=0;k<14;k++){
    for(int &t:orig[k])cin>>t;
    for(int &t:X)cin>>t;
    fill_n(dista[k],256,5);
    Hand A{};extend(k,0,0,0,A);
 }
 for(auto &e:E){
    cin>>e.i>>e.j;
    for(int h=0;h<16;h++)cin>>dummy;
 }
 for(auto &g:G)g.read();
 int p,q,a,b;
 while(cin>>p>>q>>a>>b){
    Word W[13];
    for(int k=0;k<13;k++)for(int i=0;i<14;i++)W[k][i]=orig[i][k];
    W[p]=G[a/16384].eval(a%16384);
    W[q]=G[b/16384].eval(b%16384);
    for(int r=0;r<13;r++)if(r!=p && r!=q){
        trial++;
        for(int i=0;i<14;i++){
           first[i]=0;for(int k=0;k<13;k++)if(k!=r)first[i]^=W[k][i];
        }
        for(auto &e:E)e.init(W,r);
        B N=0;vector<int> ans;
        bool old=false;
        for(int h=0;h<360;h++){
           auto &g=G[h];g.ans.clear();g.count=g.visits=0;
           Word V{};
           for(int t=0;t<2;t++)g.dfs(V,0,t<<13,t);
           N+=g.visits;
           for(int v:g.ans){
              if(g.eval(v)==W[r])old=true;
              else ans.push_back(h*16384+v);
           }
        }
        assert(old);
        cout<<(trial-1)/11<<" "<<r<<" "<<N;
        for(int t:ans)cout<<" "<<t;
        cout<<endl;
    }
    cerr<<trial<<endl;
 }
}
"""


def run():
    data = read("issued_tail", 64)["data"]
    s = stock() + "".join(" ".join(map(str, t["changes"])) + "\n" for t in data)
    with TemporaryDirectory() as d:
        path = Path(d) / "three"
        check_output(
            ["g++", "-x", "c++", "-", "-std=c++20", "-O2", "-march=native", "-o", path],
            text=True,
            input=CODE,
        )
        result = check_output([path], text=True, input=s)
    found = []
    visits = Counter()
    for line in result.splitlines():
        j, r, n, *V = map(int, line.split())
        visits[j] += n
        assert r not in data[j]["changes"][:2]
        found.append([j, r, n, V])
    assert len({(j, r) for j, r, n, V in found}) == 330
    return {
        "inventory": found,
        "visits": sorted(visits.items()),
        "other": sum(len(V) for j, r, n, V in found),
    }


if __name__ == "__main__":
    emit(run)
