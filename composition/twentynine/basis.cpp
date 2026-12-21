#include "../twentythree/forced.h"
// No plane index, side filtering, cache or early candidate ordering.
// Redo a reported failure from its labelled projections.
bool rejects(const Space &s, int budget) {
  int r = s.rank();
  assert(r >= 7 && r <= 9 && r < budget && r >= budget - 3);
  Cut c;
  Basis b;
  Work w;
  c.cache.resize(1 << r);
  for (int j = 0; j < r; j++) {
    b.add(1u << j);
    c.companion[j] = s.piv[j];
  }
  if (r + 3 == budget) {
    Probe p(c, b);
    return reason(p);
  }
  return test(c, b, w, budget);
}

using namespace std;
using K = array<unsigned long long,2>;
int main(){
 Term a[23];
 for(auto &t:a)for(auto &u:t)cin>>u;
 int side; U m,u,v[128];
 while(cin>>m>>side>>u){
   Tensor z;
   for(int i=0;i<23;i++) if(m>>i&1)z.push_back(a[i]);
   z=project(z,side,u);
   v[0]=0;
   for(int i=1;i<128;i++)if(i&(i-1))v[i]=v[i&(i-1)]^v[i&-i];else cin>>v[i];
   map<K,int> memo;
   int tested[8]={};
   auto fail=[&](const array<int,7>& b,int mask){
     int l[128]={},n=0;U y[7]; K key{};
     for(int j=0;j<7;j++)if(mask>>j&1){
       for(int i=0;i<(1<<n);i++){
          int x=l[i+(1<<n)]=l[i]^b[j]; assert(x);
          key[x/64]|=1ull<<(x%64);
       }
       y[n++]=v[b[j]];
     }
     auto [it,novel]=memo.emplace(key,0);
     if(!novel)return it->second;
     tested[n]++;
     Tensor w=z;
     for(int i=0;i<n;i++){
       w=project(w,side,y[i]);
       for(int j=i+1;j<n;j++)if(y[j]&(y[i]&-y[i]))y[j]^=y[i];
     }
     int r=0, budget=13-n;
     if(n==1){InnerSpan p;if(p.fails(w))r=1+p.side;}
     else if(n==2){Lower p;if(p.fails(w,1))r=1+p.leg;}
     else if(cover(w)>budget)for(int j=0;j<3;j++){
       Space s(w,j);int rank=s.rank();
       if(rank>budget){r=1+j;break;}
       if(rank>=7&&rank<budget&&rank+3>=budget&&rejects(s,budget)){r=1+j;break;}
       // At equality the entire slice space must be spanned by rank-one elements.
       if(rank==budget&&rank>=6&&Index(s,false).ones.rank<rank){r=1+j;break;}
     }
     return it->second=r;
   };
   vector<int> masks[8];for(int j=1;j<128;j++)masks[__builtin_popcount(j)].push_back(j);
#ifdef FOURTH_EXCHANGE
#ifdef XXXI_EXCHANGE
#include "../thirtyone/five.inc"
#else
#include "../thirty/four.inc"
#endif
#else
   int nprev;cin>>nprev;
   int count[8]={};
   vector<int> output;
   auto trial=[&](array<int,7> b,int d){
     count[0]++;
     for(int n=1;n<=7;n++){
       for(int r:masks[n])if(fail(b,r))return;
       count[n]++;
     }
     output.push_back(d);
     for(int j=4;j<7;j++)output.push_back(b[j]);
   };
   if(nprev){
     for(int i=0;i<nprev;i++){
       int d,x,y;cin>>d>>x>>y;
       array<int,7> b;int t=0;
       for(int j=1;j<128;j*=2)if(!(j&d))b[t++]=j;
       b[5]=x;b[6]=y;trial(b,d);
     }
   }else for(int d:masks[3]){
     array<int,7> b{};int t=0;
     for(int j=1;j<128;j*=2)if(!(j&d))b[t++]=j;
     for(int x=1;x<128;x++)if((x&(x-1))&&(x&d)){
       b[4]=x;
       for(int y=1;y<x;y++)if((y&(y-1))&&(y&d)&&((x^y)&d)){
         b[5]=y;
         for(int h=1;h<y;h++)if((h&(h-1))&&(h&d)&&((x^h)&d)&&((y^h)&d)&&((x^y^h)&d)){
            b[6]=h;trial(b,d);
         }
       }
     }
   }
   cout<<m;
   for(int x:count)cout<<" "<<x;
   for(int x:tested)cout<<" "<<x;
   for(int x:output)cout<<" "<<x;
   cout<<endl;
#endif
 }
}
