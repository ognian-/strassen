// Exact min-plus partitions of the sixteen immutable policy labels.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
using namespace std;
constexpr int N=65536, Inf=1<<27;
struct Choice {int val=Inf; int take=0;};
int cost[N],size0[N];
struct Surface{
  int k,b;
  vector<vector<array<Choice,16>>> tab;
  Surface(int k_,int b_):k(k_),b(b_),tab(k+1,vector<array<Choice,16>>(N)){}
  void run(){
    int wmax=16-k-b+1;
    for(int s=1;s<N;++s)tab[1][s][max(0,size0[s]-b)]={cost[s],s};
    auto join=[&](int layer,int s){
      if(size0[s]<layer || size0[s]>16-k+layer)return;
      auto &d=tab[layer][s];
      int l=s&-s,rest=s-l;
      // Every split once, by insisting that the first group contains the lowest bit.
      for(int mask=rest; ; mask=(mask-1)&rest){
        int block=mask|l, other=s^block;
        if(size0[other]>=layer-1){
          auto &a=tab[layer-1][other];
          int e=max(0,size0[block]-b);
          int need=max(0,size0[other]-b*(layer-1));
          int cap=max(0,size0[other]-b-(layer-2));
          int x=cost[block];
          for(int u=need;u<=cap;++u){
            if(x+a[u].val<d[e+u].val)d[e+u]={x+a[u].val,block};
          }
        }
        if(!mask)break;
      }
    };
    for(int i=2;i<k;++i)for(int s=1;s<N;++s)join(i,s);
    join(k,N-1);
    int best=Inf;
    for(int u=0;u<=wmax;++u){
      int v=tab[k][N-1][u].val;
      if(v>=best)continue;
      best=v;
      int s=N-1,t=u;
      cout<<k<<" "<<b<<" "<<u<<" "<<v;
      for(int i=k;i>=1;--i){
        int a=tab[i][s][t].take;
        assert(a && (a&s)==a);
        cout<<" "<<a;
        t-=max(0,size0[a]-b);
        s^=a;
      }
      assert(!s && !t);
      cout<<"\n";
    }
  }
};
int main(){
  for(int s=0;s<N;++s)size0[s]=__builtin_popcount(s);
  while(cin>>cost[0]){
    for(int s=1;s<N;++s)cin>>cost[s];
    for(auto [k,b] : vector<pair<int,int>>{{3,6},{4,4},{4,5},{5,4},{6,3}})Surface(k,b).run();
    cout<<"done\n";
  }
}
