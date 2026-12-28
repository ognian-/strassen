// Anonymous decision classes, purchasing one next digit at a time.
// The memo key keeps the paid prefix and its answers in register order.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>
#include <gmpxx.h>
using namespace std;
using Count=mpz_class;
using Bits=uint64_t;
struct Cell {int x,y,z; Bits heads; Count count; string code;};
using Menu=vector<Cell>;
const Menu leftleaf={{0,0,2,0,1,"00"}}, rightleaf={{0,0,2,0,1,"01"}}, empty;
using Labels=vector<int>;
using Lists=array<Labels,2>;
int m,n,depth;
array<int,38> paid{};
vector<array<Bits,8>> words;
unordered_map<Bits,Menu> cache;
int nodes=0;
array<string,38> address;
inline bool smaller(const Cell& a, const Cell& b){
 return a.x<=b.x && a.y<=b.y && a.z<=b.z && (a.x<b.x || a.y<b.y);
}
// Equal depth sums with different program lengths can tie when storage is free.
void offer(Menu& M,Cell r){
 for(auto& s:M){
  if(smaller(s,r))return;
  if(s.x==r.x && s.y==r.y && s.z==r.z){
   s.heads|=r.heads;
   s.count+=r.count;
   if(s.code>r.code)s.code=move(r.code);
   return;
  }
 }
 erase_if(M,[&](const Cell& s){return smaller(r,s);});
 M.push_back(move(r));
}
Bits add_key(Bits key,int j,int b){
 int i=0;
 Bits low=0;
 while(key && (int(key&127)-1)/2<j){
  low|=(key&127)<<i;
  i+=7;
  key>>=7;
 }
 return (((key<<7)|Bits(1+2*j+b))<<i)|low;
}
// A one-step completion needs one register separating all positives from
// all negatives. Check both orientations and stop as soon as neither remains.
// Necessary condition on a single root-to-answer path. Every opposite
// reply must differ in some bought digit. Any subset of opponents gives
// a valid filter. An expensive filter is simply discarded in full.
struct Allocation{
 vector<pair<int,int>> buy;
};
struct Filter{
 int anchor;
 vector<Allocation> paths;
};
vector<Filter> filters;
vector<int> which;
int rare,ceiling;
void prepare(const Lists& sets){
 rare=sets[0].size()<sets[1].size()?0:1;
 filters.clear();
 which.assign(n,-1);
 for(int a:sets[rare]){
  vector<pair<int,int>> score;
  for(int b:sets[1-rare]){
   int s=0;
   for(int k=0;k<min(ceiling,3);++k)s=4*s+popcount(words[b][k]^words[a][k]);
   score.emplace_back(s,b);
  }
  int usable=min<int>(192,score.size());
  partial_sort(score.begin(),score.begin()+usable,score.end());
  vector<array<unsigned char,38>> req(usable);
  for(int k=0;k<usable;++k)for(int j=0;j<m;++j){
   int d=0;
   while(d<ceiling && !(((words[a][d]^words[score[k].second][d])>>j)&1))++d;
   req[k][j]=d+1;
  }
  Filter f;
  f.anchor=a;
  int visits=0;
  auto visit=[&](auto&& self,int used)->bool{
   if(++visits>384)return false;
   int best=0,pivot=-1;
   for(int k=0;k<usable;++k){
    int least=ceiling+1;
    for(int j=0;j<m;++j){
     least=min(least,req[k][j]-paid[j]);
     if(least<=0)break;
    }
    if(least>best){best=least;pivot=k;}
   }
   if(best+used>ceiling)return true;
   if(pivot<0){
    Allocation plan;
    for(int j=0;j<m;++j)if(paid[j])plan.buy.emplace_back(j,paid[j]);
    f.paths.push_back(move(plan));
    return f.paths.size()<=80;
   }
   for(int j=0;j<m;++j){
    int price=req[pivot][j]-paid[j];
    if(used+price<=ceiling){
     int old=paid[j];
     paid[j]+=price;
     bool ok=self(self,used+price);
     paid[j]=old;
     if(!ok)return false;
    }
   }
   return true;
  };
  if(visit(visit,0)){
   which[a]=filters.size();
   filters.push_back(move(f));
  }
 }
}
Bits possible(const Lists& sets,int rem){
 Bits all=(Bits(1)<<m)-1;
 if(rem==1)return all;
 Bits legal=all;
 int tried=0;
 for(int a:sets[rare]){
  if(which[a]<0)continue;
  const auto& f=filters[which[a]];
  Bits allowed=0;
  for(const auto& row:f.paths){
   int need=0;
   Bits clip=0;
   for(auto [j,k]:row.buy)if(k>paid[j]){
    need+=k-paid[j];clip|=Bits(1)<<j;
   }
   if(need<rem){allowed=all;break;}
   if(need==rem)allowed|=clip;
  }
  legal&=allowed;
  if(!legal||++tried==4)break;
 }
 return legal;
}
struct Finish{
 Bits up,down;
 int x=0,y=0;
 explicit Finish(Bits mask):up(mask),down(mask){}
 bool add(int sign,Bits v){
  if(sign){++y;up&=v;down&=~v;}else{++x;up&=~v;down&=v;}
  return up||down||!x||!y;
 }
 Cell row()const{
  if(!y)return leftleaf[0];
  if(!x)return rightleaf[0];
  Bits f=up|down;
  int i=countr_zero(f);
  return {x,y,11,f,popcount(f),address[i]+((up>>i&1)?"0001":"0100")};
 }
};
Menu last(const Lists& sets,const vector<Bits>& vals,int rem){
 Menu out;
 Bits mask=(Bits(1)<<m)-1;
 int x=sets[0].size(),y=sets[1].size();
 if(rem==1){
  Finish f(mask);
  for(int s:{1,0})for(int a:sets[s])if(!f.add(s,vals[a]))return {};
  return {f.row()};
 }
 for(Bits avail=possible(sets,rem);avail;avail&=avail-1){
  int j=countr_zero(avail);
  Finish f[2]={Finish(mask),Finish(mask)};
  Bits mid=Bits(1)<<j;
  bool ok=true;
  for(int k=0;k<max(x,y)&&ok;++k){
   for(int s:{0,1}){
    if(k>=(s?y:x))continue;
    int a=sets[s][k];
    Bits v=vals[a];
    int b=(v>>j)&1;
    if(!f[b].add(s,(v&~mid)|(words[a][paid[j]+1]&mid))){ok=false;break;}
   }
  }
  if(!ok)continue;
  Cell a=f[0].row(),b=f[1].row();
  offer(out,{x+a.x+b.x,y+a.y+b.y,7+a.z+b.z,mid,a.count*b.count,address[j]+a.code+b.code});
 }
 return out;
}
const Menu& solve(const Lists& sets,vector<Bits>& vals,int rem,Bits key){
 if(sets[1].empty())return leftleaf;
 if(sets[0].empty())return rightleaf;
 if(auto p=cache.find(key);p!=cache.end())return p->second;
 ++nodes;
 if(rem<=2)return cache.emplace(key,last(sets,vals,rem)).first->second;
 Menu out;
 int x=sets[0].size(),y=sets[1].size();
 for(Bits avail=possible(sets,rem);avail;avail&=avail-1){
  int j=countr_zero(avail);
  Bits mid=Bits(1)<<j;
  Lists child[2];
  ++paid[j];
  for(int s:{1,0}){
   for(int a:sets[s]){
    child[(vals[a]>>j)&1][s].push_back(a);
    vals[a]=(vals[a]&~mid)|(words[a][paid[j]]&mid);
   }
  }
  // Inspect the branch with more unresolved rare labels first.
  int s=child[1][1].size()>child[0][1].size();
  const auto& R=solve(child[s],vals,rem-1,add_key(key,j,s));
  if(!R.empty()){
   const auto& L=solve(child[1-s],vals,rem-1,add_key(key,j,1-s));
   for(auto& a:L)for(auto& b:R){
    offer(out,{x+a.x+b.x,y+a.y+b.y,7+a.z+b.z,mid,a.count*b.count,
                  s?address[j]+a.code+b.code:address[j]+b.code+a.code});
   }
  }
  --paid[j];
  for(auto& z:sets)for(int a:z)vals[a]=(vals[a]&~mid)|(words[a][paid[j]]&mid);
 }
 return cache.emplace(key,move(out)).first->second;
}
int main(){
 if(!(cin>>n>>m>>depth) || depth>7 || m>38)return 1;
 words.resize(n);
 for(int i=0;i<m;++i){
  string a="1";
  for(int b=5;b>=0;--b)a+=char('0'+((i>>b)&1));
  address[i]=a;
 }
 vector<Bits> root(n);
 for(int a=0;a<n;++a){
  for(int j=0;j<depth;++j)cin>>words[a][j];
  root[a]=words[a][0];
 }
 int cap;
 string bits;
 while(cin>>cap>>bits){
  Lists v;
  for(int a=0;a<n;++a)v[bits[a]-'0'].push_back(a);
  array<unordered_map<Bits,int>,2> one,two;
  for(int s:{1,0})for(int a:v[s]){++one[s][words[a][0]];++two[s][words[a][1]];}
  for(int s:{1,0})stable_sort(v[s].begin(),v[s].end(),[&](int a,int b){
   auto weight=[&](int i){return make_pair(one[1-s][words[i][0]],two[1-s][words[i][1]]);};
   return weight(a)>weight(b);
  });
  ceiling=cap;
  prepare(v);
  cache.clear();
  nodes=0;
  auto& ans=solve(v,root,cap,0);
  cout<<nodes<<" "<<ans.size()<<"\n";
  for(auto& r:ans)cout<<r.x<<" "<<r.y<<" "<<r.z<<" "<<r.heads<<" "<<r.count<<" "<<r.code<<"\n";
  cout.flush();
 }
}
