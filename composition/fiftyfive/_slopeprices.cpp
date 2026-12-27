// Compare installed Pascal lengths and all integer uniform lengths. Include
// actual descriptor alignment and state replay on one complete forward sweep.
#include <bit>
#include <numeric>
#include <vector>
#include <array>
#include <map>
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <iostream>
using namespace std;
constexpr int inf=1000000000;
struct Choice {int val=inf,st=0,u=0,v=0,k=0;};
struct Quote {array<Choice,3> c;};
struct Witness {int a=0,b=0,cost=inf,count=0; uint64_t mask=0;};
struct Record {int x,y;};
int shear(int x,int y,int q){
 if(!q)return x;
 int d=1<<(q-1);
 return ((x+(y<0?-1:1)*((abs(y)+d/2)/d)+512)&1023)-512;
}
int ceilw(int x){return (x+63)/64;}
int cross(int p,int w){return 1+((p&63)+w>64);}
struct Search{
 int n;
 vector<array<uint16_t,1152>> P;
 vector<int> own;
 vector<Record> X;
 map<pair<int,int>,Quote> memo;
 uint64_t C[49][49]={};
 long long relaxed[2]={},queries=0;
 int price[144],cap[144],g[144];
 Search(int n):n(n),P(n+1),own(n),X(n) {
  for(int m=0;m<144;m++){
    price[m]=m/12+m%12+2;
    cap[m]=2<<(m%12);
    g[m]=gcd(price[m],64);
  }
  for(int j=0;j<=48;j++){
    C[j][0]=C[j][j]=1;
    for(int k=1;k<j;k++)C[j][k]=C[j-1][k-1]+C[j-1][k];
  }
  for(int i=0;i<n;i++){
    auto &[x,y]=X[i]; cin>>x>>y;
    int least=inf;
    for(int q=0;q<8;q++){
      int z=shear(x,y,q);
      if(abs(z)<least){own[i]=q;least=abs(z);}
      for(int m=0;m<144;m++){
        int a=1<<(m/12),b=1<<(m%12),j=q*144+m;
        P[i+1][j]=P[i][j]+(abs(z)>=a||y< -b||y>=b);
      }
    }
  }
 }
 // Unrestricted partition lower bound. Keep the final absolute value, relax
 // escape capacity, roundings, descriptor alignment and pinned rank.
 void bounds(){
  int low[2][1152]={};
  long long D[2]={};
  for(int i=0;i<n;i++){
    int best[2]={inf,inf};
    for(int j=0;j<1152;j++){
        int m=j%144;
        auto raw=P[i+1][m]-P[i][m];
        int w=price[m];
        for(int p=0;p<2;p++){
          auto term=[&](int h,int k){return (8+p)*(w*h+22*k)+p*((128-g[m])*h+62*k);};
          low[p][j]=min(low[p][j],int(D[p])-term(i,P[i][j]));
          int z=low[p][j]+term(i+1,P[i][j]+raw)+64*(p?1:4);
          best[p]=min(best[p],z);
        }
    }
    for(int p=0;p<2;p++)D[p]=best[p];
  }
  for(int p=0;p<2;p++)relaxed[p]=8+p+(D[p]+63)/64;
 }
 Quote evaluate(int i,int h){
    int end=i+h-1;
    Quote out;
    int replay=i?own[end]:0;
    for(int q=0;q<(i?8:1);q++){
        for(int m=0;m<144;m++){
            int u=m/12+1,v=m%12+1;
            int w=price[m];
            int raw=P[end+1][m]-P[end][m];
            int k=P[end][q*144+m]-P[i][q*144+m]+raw;
            if(k>cap[m])continue;
            int z=w*h;
            int body=ceilw(z+22*k);
            int bytes=4+8*body;
            if(bytes<out.c[0].val)out.c[0]={bytes,q,u,v,k};
            int first=(32-((3*(z>>1))&31))&31;
            int side=(z&1)?0:(k+31-first)>>5;
            int R=2*h+k+body-1-((h-1)*g[m]>>6)-side;
            if(bytes+R<out.c[1].val)out.c[1]={bytes+R,q,u,v,k};
            if(q==replay){
              int extra=i&&h>1?1+cross((h-1)*w,w)+(raw?cross(z+22*(k-1),22):0):0;
              if(bytes+R+extra-1<out.c[2].val)out.c[2]={bytes+R+extra-1,q,u,v,k};
            }
        }
    }
    return out;
 }
 Quote cached(int i,int h){
    ++queries;
    auto [it,new_]=memo.try_emplace({i,h});
    if(new_)it->second=evaluate(i,h);
    return it->second;
 }
 int surcharge(int j,int h){return ((3*j)&7)>5?h:0;}
 void end(Witness &W,int a,int b,int z,int k,uint64_t mask,int model){
    uint64_t count=0;
    if(a<b){
      for(int i=0;i<k;i++){
        int h=n-(k-1)*a-(b-a)*i;
        if(h>0&&h<=b)count+=C[k-1][i];
      }
    }else count=1;
    assert(count);
    int bits=bit_width(count-1),br=(bits+7)/8;
    z+=8+(model!=0);
    if(model==1)z+=(bits+4)/5;
    if(model==2)z+=br+(br?1+(((3*k)&7)+br>8):0);
    if(z<W.cost)W={a,b,z,k,mask};
 }
 void solve(int a,int b,Witness*W){
    int dp[49][3],next[49][3];
    uint64_t path[49][3]={},temp[49][3]={};
    for(auto &k:dp)for(int &v:k)v=inf;
    for(int &v:dp[0])v=0;
    for(int j=0;j<48;j++){
      bool has=false;
      for(auto &k:next)for(int &v:k)v=inf;
      for(int i=0;i<=j;i++){
        int p=(j-i)*a+i*b;
        if(p>=n||dp[i][0]==inf)continue;
        int r=n-p;
        if(r<=b){
            auto Q=cached(p,r);
            for(int q=0;q<3;q++)end(W[q],a,b,dp[i][q]+Q.c[q].val+(q==2?surcharge(j,r):0),j+1,path[i][q],q);
        }
        if(j==47)continue;
        for(int y=0;y<2;y++){
            int h=y?b:a;
            if(h>=r)continue;
            has=true;
            auto Q=cached(p,h);
            for(int q=0;q<3;q++){
                int z=dp[i][q]+Q.c[q].val+(q==2?surcharge(j,h):0);
                if(z<next[i+y][q]){
                    next[i+y][q]=z;
                    temp[i+y][q]=path[i][q]|(uint64_t(y)<<j);
                }
            }
        }
      }
      if(!has)break;
      swap(next,dp);swap(temp,path);
    }
 }
 void show(const Witness&W,int q){
   cout<<W.a<<' '<<W.b<<' '<<W.cost<<' '<<W.count;
   int p=0;
   for(int j=0;j<W.count;j++){
      int h=j+1==W.count?n-p:(W.a==W.b||!(W.mask>>j&1))?W.a:W.b;
      Choice z=evaluate(p,h).c[q];
      cout<<' '<<h<<' '<<z.st<<' '<<z.u<<' '<<z.v<<' '<<z.k;
      p+=h;
   }
   assert(p==n); cout<<'\n';
 }
 void run(vector<int> lengths){
    bounds();
    Witness B[3],W[3];
    for(int a=(n+254)/255;a<=n;a++){
      int z[3]={};int j=0;
      for(int p=0;p<n;p+=a,j++){
        int h=min(a,n-p);
        auto Q=evaluate(p,h);
        for(int q=0;q<3;q++)z[q]+=Q.c[q].val+(q==2?surcharge(j,h):0);
      }
      for(int q=0;q<3;q++)end(B[q],a,a,z[q],j,0,q);
    }
    for(auto &z:B)lengths.push_back(z.a);
    sort(lengths.begin(),lengths.end());
    lengths.erase(unique(lengths.begin(),lengths.end()),lengths.end());
    for(int a:lengths)for(int b:lengths)if(a<b&&b<=n&&48*b>=n)solve(a,b,W);
    cout<<lengths.size()<<' '<<memo.size()<<' '<<queries<<' '<<relaxed[0]<<' '<<relaxed[1]<<'\n';
    for(int q=0;q<3;q++){show(B[q],q);show(W[q],q);}
    cout<<flush;
 }
};
int main(){
 int m;cin>>m;
 vector<int> lengths(m);for(int &x:lengths)cin>>x;
 int n;while(cin>>n)Search(n).run(lengths);
}
