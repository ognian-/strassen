// Price all pairs of promotions by exact two-by-two pivots on the same six rows.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
using namespace std;

constexpr int n=429,N=435;
int G[6][N], cap[N], T[6][N];
struct Stat{int quantity=0;array<int,4> sample;};
using Score=array<int,3>;
map<Score,Stat> counts;
void solve(int a,int b,int x,int y,int det){
    int u=-G[b][y]*det,v=G[a][y]*det;
    int w=G[b][x]*det,z=-G[a][x]*det;
    for(int h=0;h<N;h++){
        T[a][h]=u*G[a][h]+v*G[b][h];
        T[b][h]=w*G[a][h]+z*G[b][h];
    }
    for(int k=0;k<6;k++)if(k!=a&&k!=b){
        int c=G[k][x],d=G[k][y];
        for(int h=0;h<N;h++)T[k][h]=G[k][h]+c*T[a][h]+d*T[b][h];
    }
    int price[6]={};
    for(int k=0;k<6;k++){
        assert(T[k][x]==-(k==a)&&T[k][y]==-(k==b));
        for(int h=0;h<N;h++)price[k]=max(abs(T[k][h]),price[k]);
    }
    int combined=0,service=0,relaxed=0;
    for(int j=0;j<n;j++){
        int h=j==x?n+a:j==y?n+b:j;
        int p=1000000000;
        for(int k=0;k<6;k++)
            if(abs(T[k][h])==1)p=min(p,price[k]);
        if(p==1000000000){++combined;p=cap[h];}
        assert(p>=cap[h]);
        relaxed=max(relaxed,cap[h]);
        service=max(service,p);
    }
    auto &s=counts[{combined,service,relaxed}];
    if(!s.quantity++)s.sample={a,b,x,y};
}
int main(){
    for(auto &row:G) for(int &v:row){cin>>v;assert(cin&&abs(v)<=100);}
    for(int &v:cap){cin>>v;assert(cin&&v>0);}
    for(int a=0;a<6;a++)for(int b=a+1;b<6;b++)
        for(int x=0;x<n;x++)for(int y=x+1;y<n;y++){
            int d=G[a][x]*G[b][y]-G[a][y]*G[b][x];
            if(abs(d)==1)solve(a,b,x,y,d);
        }
    for(auto &[p,s]:counts){
        for(int i:p)cout<<i<<" ";
        cout<<s.quantity;
        for(int i:s.sample)cout<<" "<<i;
        cout<<"\n";
    }
}
