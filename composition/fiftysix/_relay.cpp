// LVI. Keep the end matching free in every three-prefix comparison.
// Dual row lower bounds use all spare columns, including newly vacant ones.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <utility>
#include <vector>
using namespace std;

using End = __uint128_t;
constexpr int inf = 1'000'000;
struct Path {
  int n, count, limit;
  int p[5];
  int prefix(const int *D) const {
    int t=0;
    for(int i=1;i<=n-(p[n]>=63);i++)
      t+=popcount(unsigned(D[p[i]] ^ D[p[i-1]]));
    return t;
  }
};
struct EndRow {
  int origin, fee, allowance;
};
vector<Path> paths;
vector<int> through[63],head[63];
int stamp=0, seen[10000]{}, row[63]{}, D[63], dual[128],base[63], old[10000]{};
int g[128][128],cost[63][128];
int total;
vector<int> spare;
int code[126];
struct Trial {
  int base=0, path=0, price=0, match=0, best=inf, ties=0;
  vector<pair<int,int>> changes;
};
Trial result[2];

void check(int id, int u, int v, int w, int empty) {
  // u <- v <- w <- u, or v <- empty if w=-1.
  auto &T=result[id];
  ++T.base;
  ++stamp;

  int A[3]={u,v,w};
  int a=D[u],b=D[v],c=w<0?empty:D[w];
  D[u]=b;D[v]=c;if(w>=0)D[w]=a;
  auto visit=[&]() {
    int bill=total;
    for(int i:A) if(i>=0)
      for(int j:through[i]) if(seen[j]!=stamp) {
        seen[j]=stamp;
        auto &p=paths[j];
        int z=p.prefix(D);
        if(z>p.limit)return;
        bill+=p.count*(z-old[j]);
        int y=p.p[p.n]-63;
        if(y>=0&&row[y]!=stamp){row[y]=stamp;}
      }
    ++T.path;
    int lower=bill;
    for(int x:spare)lower+=dual[x];
    if(w<0)lower-=dual[empty];
    vector<int> F;
    for(int x:spare)if(x!=empty)F.push_back(x);
    if(w<0)F.push_back(a);
    for(int h=0;h<63;h++){
      int out=base[h];
      if(row[h]==stamp || w<0){
        EndRow B[32];
        int n=0;
        for(int j:head[h]){
          auto &p=paths[j];
          assert(n<32);
          B[n++]={D[p.p[p.n-1]],p.count,p.limit-p.prefix(D)};
        }
        auto calc=[&](int x){
          int r=0;
          for(int i=0;i<n;i++){
            int d=g[B[i].origin][x];
            if(d>B[i].allowance)return inf;
            r+=B[i].fee*d;
          }
          return r;
        };
        if(row[h]==stamp){
          out=inf;
          for(int x:F)out=min(out,calc(x)-dual[x]);
        } else out=min(out,calc(a));
      }
      if(out>=inf)return;
      lower+=out;
    }
    if(lower>14165)return;
    ++T.price;
    // Hungarian matching. Compare every remaining candidate rigorously.
    for(int i=0;i<63;i++)for(int x:F){
      int t=0;
      for(int j:head[i]){
        auto &p=paths[j];
        int d=g[D[p.p[p.n-1]]][x];
        if(p.prefix(D)+d>p.limit){t=inf;break;}
        t+=p.count*d;
      }
      cost[i][x]=t;
    }
    int P[66]{},U[64]{},V[66]{},from[66]{};
    for(int i=1;i<=63;i++){
      P[0]=i;
      int m[66],j=0;fill(m,m+66,inf);
      bool used[66]{};
      do{
        used[j]=true;
        int step=inf, to=0;
        for(int h=1;h<=65;h++)if(!used[h]){
          int d=cost[P[j]-1][F[h-1]]-U[P[j]]-V[h];
          if(d<m[h]){m[h]=d;from[h]=j;}
          if(m[h]<step){step=m[h];to=h;}
        }
        if(step>=inf/2)return;
        for(int h=0;h<=65;h++)
          if(used[h]){U[P[h]]+=step;V[h]-=step;}
          else m[h]-=step;
        j=to;
      }while(P[j]);
      do{int z=from[j];P[j]=P[z];j=z;}while(j);
    }
    ++T.match;
    int value=bill-V[0];
    if(value<T.best){
      T.best=value;
      T.changes.clear();
      for(int x:A)if(x>=0)T.changes.emplace_back(x,D[x]);
    }
    T.ties+=value==14165;
  };
  visit();
  D[u]=a;D[v]=b;if(w>=0)D[w]=c;
}

int main(){
  int n;
  cin>>n>>total;
  for(int &x:D)cin>>x;
  for(int i=0;i<65;i++){int x,v;cin>>x>>v;spare.push_back(x);dual[x]=v;}
  for(int &x:base)cin>>x;
  for(int i=0;i<128;i++)for(int j=0;j<128;j++)g[i][j]=popcount(unsigned(i^j));
  assert(n<10000);
  for(int j=0;j<n;j++){
    Path p{};
    cin>>p.n>>p.count>>p.limit;
    for(int i=0;i<=p.n;i++){
      int x;cin>>x;p.p[i]=x;
      if(x<63)through[x].push_back(j);else head[x-63].push_back(j);
    }
    old[j]=p.prefix(D);
    paths.push_back(p);
  }
  for(int i=1;i<63;i++)for(int j=i+1;j<63;j++){
    for(int h=j+1;h<63;h++){
      check(0,i,j,h,-1);check(0,i,h,j,-1);
    }
    for(int h:spare){check(1,i,j,-1,h);check(1,j,i,-1,h);}
  }
  for(auto &t:result) {
    cout<<t.base<<" "<<t.path<<" "<<t.price<<" "<<t.match<<" "<<t.best<<" "<<t.ties;
    for(auto [i,x]:t.changes)cout<<" "<<i<<" "<<x;
    cout<<"\n";
  }

  // Toggle every bit in t exactly on the subcube x & mask == b.
  // mask and t are disjoint, so this is an involution.
  for(int &x:code)cin>>x;
  int tested=0,passed=0,win=0,ties=0,best=14165,hit[3]={};
  for(int t=1;t<128;t++){
    int dims=127^t;
    for(int mask=dims;mask;mask=(mask-1)&dims){
      for(int b=mask;;b=(b-1)&mask){
        ++tested;
        int W[126];
        for(int i=0;i<126;i++)
          W[i]=code[i]^(((code[i]&mask)==b)?t:0);
        bool ok=true;
        int bill=0;
        for(auto &p:paths){
          int n=0;
          for(int i=1;i<=p.n;i++)
            n+=g[W[p.p[i]]][W[p.p[i-1]]];
          if(n>p.limit){ok=false;break;}
          bill+=p.count*n;
        }
        if(ok){
          ++passed;
          ties+=bill==14165;
          win+=bill<14165;
          if(bill<best){best=bill;hit[0]=t;hit[1]=mask;hit[2]=b;}
        }
        if(!b)break;
      }
    }
  }
  cout<<tested<<" "<<passed<<" "<<win<<" "<<ties<<" "<<best;
  for(int x:hit)cout<<" "<<x;
  cout<<"\n";
}
