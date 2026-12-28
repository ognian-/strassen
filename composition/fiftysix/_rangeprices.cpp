// LVI. Integer price envelopes for arbitrary block lengths.
// Reuse the LV exact interval and fixed-length-pair optimiser.
#define main archive_driver
#include "../fiftyfive/_slopeprices.cpp"
#undef main
#include <set>
constexpr int fees[]={0,4,16,64};
constexpr int lanes=size(fees);
using Vec=array<int,lanes>;
using Floor=array<Vec,3>;
struct Frontier:Search{
 using Search::Search;
 // Minimize in units of 1/64. Each lane uses one block price.
 Floor lower(){
   Floor D={},low[1152];
   for(auto &t:low)for(auto &u:t)u.fill(inf/2);
   for(int i=0;i<n;i++){
     Floor best;
     for(auto &b:best)b.fill(inf);
     for(int q=0;q<8;q++){
       if(!i&&q)continue;
       for(int m=0;m<144;m++){
         int j=144*q+m,k=P[i][j],r=P[i+1][m]-P[i][m];
         int a=8*price[m], b=9*price[m]+128-g[m];
         int t0=a*i+176*k,t1=b*i+260*k;
         int u0=t0+a+176*r+256;
         int u1=t1+b+260*r+130+g[m];
         for(int l=0;l<lanes;l++){
           int add=64*fees[l];
           int &x=low[j][0][l], &y=low[j][1][l], &z=low[j][2][l];
           x=min(x,D[0][l]-t0);
           y=min(y,D[1][l]-t1);
           if(i)z=min(z,D[2][l]-t1);
           best[0][l]=min(best[0][l],x+u0+add);
           best[1][l]=min(best[1][l],y+u1+add);
           // First block always absolute. All later ones choose
           // the shear determined by the absolute final pair.
           if(!q)best[2][l]=min(best[2][l],u1-64+add);
           if(q==own[i])best[2][l]=min(best[2][l],z+u1-64+add);
         }
       }
     }
     D=best;
   }
   return D;
 }
 void improve(){
   auto y=lower();
   for(auto &row:y)for(int z:row)cout<<z<<' ';
   cout<<'\n';
   Witness W[3];set<pair<int,int>> tried;
   auto fit=[&](int a,int b){
     if(a>0 && a<b && b<=n && b*48>=n && tried.emplace(a,b).second)solve(a,b,W);
   };
   for(int i=0;i<3;i++){int a,b;cin>>a>>b;fit(a,b);}
   // Finite descent. Each change of incumbent strictly reduces
   // at least one of the three integer objectives.
   for(int step:{16,4,1}){
     bool more=true;
     while(more){
       more=false;
       Witness old[3];copy_n(W,3,old);
       for(auto z:old)for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
         fit(z.a+step*i,z.b+step*j);
       }
       for(int i=0;i<3;i++)more|=W[i].cost<old[i].cost;
     }
   }
   cout<<tried.size()<<' '<<memo.size()<<' '<<queries<<'\n';
   for(int i=0;i<3;i++)show(W[i],i);
   cout<<flush;
 }
};
int main(){
 int n;while(cin>>n)Frontier(n).improve();
}
