// Guard moments and exact trace collisions for a single stride component.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <tuple>
#include <vector>
using namespace std;
using Z=__int128_t;
using M=array<Z,6>;
using P=vector<pair<int,int>>;

struct Shift {
  M m[6]{};
  explicit Shift(int z) {
    for(int i=0;i<6;++i) {
      m[i][i]=1;
      for(int j=i-1;j>=0;--j) m[i][j]=m[i][j+1]*(j+1)*z/(i-j);
    }
  }
  M apply(M x) const {
    for(int i=5;i>0;--i)
      for(int j=0;j<i;++j) x[i]+=m[i][j]*x[j];
    return x;
  }
};
struct Choice {
  int src,v[2];
  Shift plus[2],minus[2];
  Choice(int j,int a,int b):src(j),v{a,b},plus{Shift(a),Shift(b)},minus{Shift(-a),Shift(-b)} {}
  int bit(int x) const {return (x>>src)&1;}
};
using Key=tuple<Z,Z,Z,int>;
Key measure(const vector<Choice>& chart,int x) {
  M out{};
  for(int t=0;t<2;++t) {
    M alpha{},beta{};
    (t?beta:alpha)[0]=1;
    for(const Choice& ch:chart) {
      int b=ch.bit(x);
      for(int j=0;j<6;++j) beta[j]+=alpha[j];
      M next=ch.minus[b].apply(beta);
      beta=ch.plus[b].apply(alpha);
      alpha=next;
    }
    for(int j=0;j<6;++j) out[j]+=(t?beta:alpha)[j];
  }
  return {out[3],out[5],out[1],x};
}

P add(const P& a,const P& b,int u) {
  P c;
  c.reserve(a.size()+b.size());
  size_t i=0,j=0;
  while(i<a.size()||j<b.size()){
    if(j==b.size()||(i<a.size()&&a[i].first<b[j].first+u)) c.push_back(a[i++]);
    else if(i==a.size()||b[j].first+u<a[i].first) {
      c.emplace_back(b[j].first+u,b[j].second);++j;
    } else {
      c.emplace_back(a[i].first,a[i].second+b[j].second);
      ++i;++j;
    }
  }
  return c;
}
P path(const vector<int>& v,int a,int b){
  P p{{0,1}},q=p;
  for(int i=a;i<b;++i) {
    P t=add(p,q,v[i]); q=move(p); p=move(t);
  }
  return p;
}
P polynomial(const vector<Choice>& chart,int x) {
  vector<int> v;
  for(auto& c:chart) v.push_back(c.v[c.bit(x)]);
  int n=v.size(),s=accumulate(v.begin(),v.end(),0);
  P p=add(path(v,1,n),path(v,2,n-1),v[0]);
  for(auto& [j,a]:p) j=2*j-s;
  P neg;
  for(int i=int(p.size())-1;i>=0;--i)neg.emplace_back(-p[i].first,-p[i].second);
  P answer;
  for(auto [j,a]:add(p,neg,0)) if(a&&j>0)answer.emplace_back(j,a);
  return answer;
}
int side(const P& p) {
  // Horner leading sign at two. Each coefficient mass is bounded by twice
  // the total number of independent sets (< 2^24 on these sizes).
  long long sum=0;
  int i=p.empty()?0:p.back().first;
  for(int dir:{1,-1})for(int h=0;h<(int)p.size();++h){
    auto [j,v]=p[dir>0?p.size()-1-h:h];
    j*=dir;
    while(i>j){
      if(abs(sum)>(1<<24))return sum>0?1:-1;
      sum*=2;--i;
    }
    sum+=dir*v;
  }
  return (sum>0)-(sum<0);
}
int main() {
 int n,d;
 while(cin>>n>>d){
   assert(n==7||n==15||n==23);
   assert(d<=18);
   vector<Choice> chart;
   for(int i=0;i<n;++i){
     int j,a,b;cin>>j>>a>>b;
     assert(0<=j&&j<d&&abs(a)<26000&&abs(b)<26000);
     chart.emplace_back(j,a,b);
   }
   vector<Key> all;
   int size=1<<d;
   all.reserve(size);
   for(int x=0;x<size;++x)all.push_back(measure(chart,x));
   sort(all.begin(),all.end());
   array<int,9> counts{};
   array<pair<int,int>,9> first;
   first.fill({-1,-1});
   int groups=0,large=0;
   for(int lo=0;lo<size;){
     int end=lo+1;
     while(end<size&&get<0>(all[lo])==get<0>(all[end])&&get<1>(all[lo])==get<1>(all[end]))++end;
     ++groups;
     if(end>lo+1) {
       ++large;
       int base=get<3>(all[lo]);
       map<P,int> seen;
       map<Z,map<P,int>> joint;
       int distinct1=0;
       bool diff=false;
       for(int i=lo;i<end;++i){
         auto [m3,m5,m1,x]=all[i];
         P p=polynomial(chart,x);
         seen.emplace(p,x);
         auto& t=joint[m1];
         if(t.size()==1&&t.begin()->first!=p&&!diff) {
            diff=true;
            if(first[2].first<0)first[2]={t.begin()->second,x};
         }
         t.emplace(p,x);
       }
       if(joint.size()>1){
         ++counts[0];
         if(first[0].first<0)first[0]={base,get<3>(all[end-1])};
       }
       if(diff)++counts[2];
       if(seen.size()>1){
         ++counts[1];
         if(first[1].first<0)first[1]={seen.begin()->second,seen.rbegin()->second};
       }
       array<bool,9> marked{};
       auto test=[&](const map<P,int>& cls,int start) {
         if(cls.size()<=1)return;
         auto read=[](const P& p){
           int v=p.empty()?0:p.back().second;
           int h=side(p);
           return array<int,3>{{(v>0)-(v<0),h,p.empty()}};
         };
         auto v=read(cls.begin()->first);
         for(auto& [p,x]:cls){
           auto w=read(p);
           for(int i=0;i<3;++i)if(w[i]!=v[i]&&!marked[start+i]){
             marked[start+i]=true;
             ++counts[start+i];
             if(first[start+i].first<0)first[start+i]={cls.begin()->second,x};
           }
         }
       };
       test(seen,3);
       for(auto& [_,t]:joint)test(t,6);
       distinct1=joint.size();
       assert(distinct1>=1);
     }
     lo=end;
   }
   cout<<size<<" "<<groups<<" "<<large;
   for(int i=0;i<9;++i)cout<<" "<<counts[i]<<" "<<first[i].first<<" "<<first[i].second;
   cout<<endl;
 }
}
