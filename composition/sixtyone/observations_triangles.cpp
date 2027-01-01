// Simultaneous local budgets. The unpriced remainder is always a relaxation.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>

using U = uint64_t;
using Mask = std::bitset<729>;
using Fees = std::array<int,9>;

struct Local {
  std::array<U,64> hit{};
  std::array<std::vector<U>,64> by;
  std::unordered_map<U,int> paid;
  int cost(U r) {
    if (!r) return 0;
    if (auto q=paid.find(r);q!=paid.end()) return q->second;
    if (paid.size()>10000) throw 0;
    int k=std::countr_zero(r),v=99;
    for (U q:by[k]) {
      int a=1+cost(r&~q);
      if (a<v) v=a;
      if (v==1) break;
    }
    return paid[r]=v;
  }
  std::pair<int,Mask> quote(Mask m,const std::array<Mask,64>& children) {
    std::vector<std::pair<int,int>> items;
    for (int j=0;j<729 && items.size()<64;j++) if (m[j]){
      int h=0;
      for(const auto& z:children) h+=z[j];
      items.emplace_back(h,j);
    }
    std::sort(items.begin(),items.end());
    int n=int(items.size());
    U full= n==64?~U(0):(U(1)<<n)-1;
    for(int i=0;i<64;i++)
      for(int j=0;j<n;j++)
        if (children[i][items[j].second])hit[i]|=U(1)<<j;
    for(U q:hit){
      bool subsumed=false;
      for(U t:hit) if(t!=q && !(q&~t)){subsumed=true;break;}
      if(!subsumed) for(U v=q;v;v&=v-1){
        auto &g=by[std::countr_zero(v)];
        if(std::find(g.begin(),g.end(),q)==g.end())g.push_back(q);
      }
    }
    int t=cost(full);
    Mask allowed;
    for(int i=0;i<64;i++) if (1+cost(full&~hit[i])==t) allowed|=children[i];
    return {t,allowed};
  }
};

struct Profile {
  std::array<Mask,9> parent;
  std::array<std::array<Mask,64>,9> children;
  std::array<Mask,9> base;
  std::array<std::unordered_map<Mask,std::pair<int,Mask>>,9> memo;
  int limits=0;
  void read() {
    Mask full,overlap;
    for(int i=0;i<9;i++){
      for(auto &q:children[i]){
        int n,j;
        std::cin>>n;
        for(int t=0;t<n;t++){std::cin>>j;q[j]=true;}
        parent[i]|=q;
      }
      overlap|=full&parent[i];
      full|=parent[i];
    }
    if(!full.all()) throw 1;
    for(int i=0;i<9;i++) base[i]=parent[i]&~overlap;
  }
  std::pair<int,Mask> quote(int i,const Mask& x) {
    auto& cache=memo[i];
    if(auto it=cache.find(x);it!=cache.end())return it->second;
    if(x.count()>64)limits++;
    try{return cache[x]=Local().quote(x,children[i]);}
    catch(int){limits++;return cache[x]={0,parent[i]};}
  }
  // 0 fails at installation, 1 fails after new private obligations, 2 survives.
  int decide(Fees cap,std::array<Mask,9> bought,int depth=0) {
    std::array<Mask,9> maybe;
    int turn=0;
    for(;;turn++){
      Mask ok,twice;
      for(int i=0;i<9;i++){
        auto [p,v]=quote(i,bought[i]);
        if(p>cap[i])return turn?1:0;
        maybe[i]=p<cap[i]?parent[i]:v;
        twice|=ok&maybe[i];
        ok|=maybe[i];
      }
      if(!ok.all())return turn?1:0;
      bool changed=false;
      for(int i=0;i<9;i++){
        Mask force=maybe[i]&~twice&~bought[i];
        if(force.any()){changed=true;bought[i]|=force;}
      }
      if (!changed) break;
    }
    if (depth){
      Mask done;
      for(auto x:bought)done|=x;
      int tries=0;
      for(int j=0;j<729&&tries<5;j++)if(!done[j]){
        int count=0;
        for(const auto& v:maybe)count+=v[j];
        if(count!=2)continue;
        tries++;
        bool pass=false;
        for(int i=0;i<9;i++)if(maybe[i][j]){
          auto ext=bought;
          ext[i][j]=true;
          if(decide(cap,ext,depth-1)==2){pass=true;break;}
        }
        if(!pass)return 1;
      }
    }
    return 2;
  }
  void test(Fees price,int limit,int depth){
    auto X=base;
    for(int i=0;i<9;i++){
      int j;
      std::cin>>j;
      if(j>=0){
        if(!parent[j][price[i]])throw 2;
        X[j][price[i]]=true;
      }
    }
    Fees a{};
    int s=limit;
    for(int i=0;i<9;i++){
      a[i]=quote(i,X[i]).first;
      s-=a[i];
    }
    std::array<int,3> count{};
    Fees ex{};
    int example=-1;
    auto scan=[&](auto&&self,int i,int rest)->void{
      if(i==9){
        int z=decide(a,X,depth);
        if(z==2&&example<0){ex=a;example=0;}
        count[z]++;
      }else for(int d=(i==8?rest:0);d<=rest;d++){
        a[i]+=d;self(self,i+1,rest-d);a[i]-=d;
      }
    };
    if(s>=0 && s<=5)scan(scan,0,s);
    std::cout<<s;
    for(int z:count)std::cout<<" "<<z;
    for(int z:ex)std::cout<<" "<<z;
    std::cout<<" "<<limits<<"\n";
  }
};

int main() {
  int n;
  std::cin>>n;
  for (int i=0;i<n;i++) {
    Profile P;
    P.read();
    int runs,d;
    Fees price{};
    std::cin>>runs>>d;
    for(auto&v:price)std::cin>>v;
    while(runs--)P.test(price,49,d);
  }
  return !std::cin;
}
