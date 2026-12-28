// LVI. Vary terminal costs in the LIV private equalities game.
#include "../fiftyfour/questions.hpp"

struct Record {
  int low=0, high=64, question=-1;
};

template<int C> struct Service {
  using B=Bits<C>;
  struct State {
    B x,u;
    bool operator==(const State&) const=default;
  };
  struct Hash {
    size_t operator()(const State &s) const {
      uint64_t h=0;
      for(auto a:s.x.a) h=(h^(a+(h>>30)))*0x9e3779b97f4a7c15ull;
      for(auto a:s.u.a) h=(h^(a+(h>>30)))*0x9e3779b97f4a7c15ull;
      return h^(h>>27);
    }
  };
  struct Test { int weight,k; State a,b; };
  int n,l,m;
  B all,yes[29],accept[32],forced[32];
  unsigned offers[64*C];
  int protect[32],spent[32];
  B tracked;
  unsigned target;
  int floor;
  unordered_map<State,Record,Hash> memo;
  vector<array<int,3>> tree;
  long long calls=0;

  Service(int n_,int l_,int m_):n(n_),l(l_),m(m_) {
    assert(n<=64*C && l<=31 && m<=29);
    for(int i=0;i<n;++i) {
      unsigned w;
      cin>>w>>offers[i];
      assert(offers[i] && offers[i]>>l==0);
      all.set(i);
      for(int k=0;k<m;++k) if(w>>k&1) yes[k].set(i);
      for(int j=0;j<l;++j) if(offers[i]>>j&1) {
          accept[j].set(i);
          if(popcount(offers[i])==1)forced[j].set(i);
      }
    }
  }
  int end(State s,int t) const {
    // The projected deadline test stops as soon as the designated
    // truthful clients are absent, dropping all other deadlines.
    if(target && !(s.u&tracked).any()) return 0;
    for(unsigned b=offers[s.x.first()];b;b&=b-1) {
      int j=countr_zero(b);
      // Five choices is the relaxed 4+4 test. Only forced clients then pay.
      bool truth=s.u.any() && (l!=5 || (s.u&forced[j]).any());
      if(t>=(truth?protect[j]:spent[j]) && !(s.x-accept[j]).any())return j;
    }
    return -1;
  }
  bool ok(State s,int t) {
    ++calls;
    if(end(s,t)>=0)return true;
    if(t<=floor)return false;
    auto it=memo.find(s);
    if(it!=memo.end()){
      if(it->second.low>t)return false;
      if(it->second.high<=t)return true;
    }
    auto [x,u]=s;
    if(!target) {
      int used=0;
      for(int j=0;j<l;++j) if((x&forced[j]).any()) {
        bool truth=(u&forced[j]).any();
        int a=protect[j], b=spent[j];
        if(t<b || (truth && t<a))return false;
        if((x-accept[j]).any()) {
          int need=(u-accept[j]).any()?2:1;
          if(t-b<need+truth || (truth && t-a<need))return false;
        }
        used+=truth?(1<<a)+(t-a)*(1<<b):1<<b;
      }
      if(used>1<<t)return false;
    }
    Test tests[29]; int r=0;
    for(int k=0;k<m;++k) {
      B y=x&yes[k],z=x-yes[k];
      if(!y.any() || !z.any())continue;
      int a=(u&yes[k]).size(),b=(u-yes[k]).size();
      int p=y.size()+a*(t-1)+b,q=z.size()+b*(t-1)+a;
      if(target){
        p+=(y&u&tracked).size()*t;
        q+=(z&u&tracked).size()*t;
      }
      if(q>p)swap(y,z),swap(p,q);
      tests[r++]={p,k,{y|u,y&u},{z|u,z&u}};
    }
    sort(tests,tests+r,[](auto &a,auto &b){
      return a.weight<b.weight || (a.weight==b.weight && a.k<b.k);
    });
    for(int i=0;i<r;++i) if(ok(tests[i].a,t-1)&&ok(tests[i].b,t-1)){
      auto &v=memo[s];
      v.high=t;v.question=tests[i].k;
      return true;
    }
    memo[s].low=t+1;
    return false;
  }
  int emit(State s,int t){
    int i=tree.size();
    tree.push_back({});
    int j=end(s,t);
    if(j>=0)tree[i]={-1,j,0};
    else {
      Record v=memo.at(s);
      int k=v.question;
      assert(k>=0 && t>=v.high);
      int a=emit({(s.x-yes[k])|s.u,s.u-yes[k]},t-1);
      int b=emit({(s.x&yes[k])|s.u,s.u&yes[k]},t-1);
      tree[i]={k,a,b};
    }
    return i;
  }
  void solve(){
    int cap;
    while(cin>>target>>cap){
      assert(cap<=24);
      floor=cap;
      tracked={};
      for(int i=0;i<l;++i){
        cin>>protect[i];
        if(target>>i&1)tracked=tracked|forced[i];
      }
      for(int i=0;i<l;++i){
        cin>>spent[i];
        assert(protect[i]>=spent[i] && protect[i]<=10 && (!target || !protect[i]));
        floor=min(floor,spent[i]);
      }
      tree.clear();memo.clear();calls=0;
      bool win=ok({all,all},cap);
      if(win && !target)emit({all,all},cap);
      cout<<win<<' '<<calls<<' '<<memo.size()<<' '<<tree.size()<<'\n';
      for(auto [k,a,b]:tree) cout<<k<<' '<<a<<' '<<b<<'\n';
      cout.flush();
    }
  }
};
int main(){
  int n,l,m;
  cin>>n>>l>>m;
  if(n<=64)Service<1>(n,l,m).solve();
  else if(n<=128)Service<2>(n,l,m).solve();
  else if(n<=256)Service<4>(n,l,m).solve();
  else Service<5>(n,l,m).solve();
}
